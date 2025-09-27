import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
import yt_dlp

# Carpeta de descargas
descargas = str(Path.home() / "Downloads")

# Detectar ruta de ffmpeg
if getattr(sys, 'frozen', False):
    ruta_base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
else:
    ruta_base = os.path.dirname(__file__)
ffmpeg_path = os.path.join(ruta_base, "ffmpeg.exe")

# Estado global
resoluciones = []
video_info = None
cookie_path = None  # ruta seleccionada por el usuario al adjuntar

# Utilidades
def bytes_a_mb(bytes_val):
    if bytes_val is None:
        return "Desconocido"
    return f"{bytes_val / (1024*1024):.2f} MB"

# Seleccionar cookies.txt manualmente (botón)
def adjuntar_cookies():
    global cookie_path
    ruta = filedialog.askopenfilename(
        title="Seleccionar cookies.txt",
        filetypes=[("Cookies (txt)", "*.txt"), ("All files", "*.*")]
    )
    if ruta:
        cookie_path = ruta
        lbl_cookies.config(text=f"Cookies: {os.path.basename(cookie_path)}")

# Cargar resoluciones (solo video actual)
def cargar_resoluciones(event=None):
    global resoluciones, video_info
    url = entrada_url.get().strip()
    if not url:
        return
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "noplaylist": True}) as ydl:
            video_info = ydl.extract_info(url, download=False)
        formatos = video_info.get("formats", [])
        resoluciones = sorted([f for f in formatos if f.get("vcodec") != "none"], key=lambda x: x.get("height") or 0)
        opciones_res = []
        for f in resoluciones:
            height = f.get('height')
            size = bytes_a_mb(f.get('filesize') or f.get('filesize_approx'))
            if height:
                opciones_res.append(f"{height}p ({size})")
        if opciones_res:
            combo_res["values"] = opciones_res
            combo_res.current(0)
        else:
            messagebox.showerror("Error", "No se encontraron resoluciones disponibles.")
    except Exception as e:
        messagebox.showerror("Error al obtener resoluciones", str(e))

# Intentar descargar (con manejo de 403/edad)
def descargar_video():
    global resoluciones, video_info, cookie_path
    if not video_info or not resoluciones:
        messagebox.showerror("Error", "URL inválida o resoluciones no cargadas")
        return
    sel = combo_res.get()
    if not sel:
        messagebox.showerror("Error", "Selecciona una resolución")
        return
    res_seleccionada = sel.split(" ")[0]
    formato_seleccionado = None
    for f in resoluciones:
        if str(f.get("height")) == res_seleccionada.replace("p", ""):
            formato_seleccionado = f
            break
    if not formato_seleccionado:
        messagebox.showerror("Error", "Formato no encontrado")
        return

    def progreso(d):
        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate')
            descargado = d.get('downloaded_bytes', 0)
            if total:
                porcentaje = int(descargado/total*100)
                progress_var.set(porcentaje)
                progress_label.config(text=f"{porcentaje}% descargado")
                ventana.update_idletasks()
        elif d['status'] == 'finished':
            progress_var.set(100)
            progress_label.config(text="Descarga completada")

    # Evitar sobrescribir: crear ruta única
    nombre_base = video_info.get('title', 'video')
    ext = "mp4"
    ruta_final = os.path.join(descargas, f"{nombre_base}.{ext}")
    contador = 1
    while os.path.exists(ruta_final):
        ruta_final = os.path.join(descargas, f"{nombre_base}({contador}).{ext}")
        contador += 1

    # Preparar opciones básicas
    def obtener_opciones(usando_cookies_path):
        opts = {
            "ffmpeg_location": ffmpeg_path,
            # Preferir audio m4a (AAC) cuando exista; si no, fallback a best
            "format": f"bestvideo[ext=mp4][height={formato_seleccionado['height']}] + bestaudio[ext=m4a]/best",
            "noplaylist": True,
            "outtmpl": ruta_final,
            "progress_hooks": [progreso],
            "retries": 10,
            "ignoreerrors": False,
            "headers": {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        }
        if usando_cookies_path:
            opts["cookiefile"] = usando_cookies_path
        return opts

    # Intento inicial (usar cookie_path si ya adjuntado)
    opciones = obtener_opciones(cookie_path)

    # Intentar descargar y, si falla por 403/edad, preguntar por cookies y reintentar una vez
    try:
        with yt_dlp.YoutubeDL(opciones) as ydl:
            ydl.download([entrada_url.get().strip()])
        messagebox.showinfo("Éxito", f"Descarga completada en:\n{ruta_final}")
        progress_var.set(0)
        progress_label.config(text="")
        return
    except Exception as e:
        err_text = str(e).lower()
        # Detectar casos donde cookies probablemente solucionen (403 o sign in / age)
        if ("http error 403" in err_text) or ("sign in to confirm your age" in err_text) or ("age" in err_text):
            # Preguntar al usuario si quiere adjuntar cookies ahora
            if messagebox.askyesno("Error 403 / restricción de edad", "El video requiere inicio de sesión o confirmación de edad. ¿Deseas adjuntar tu cookies.txt ahora y reintentar?"):
                # Abrir diálogo para seleccionar cookies.txt
                ruta_sel = filedialog.askopenfilename(
                    title="Seleccionar cookies.txt",
                    filetypes=[("Cookies (txt)", "*.txt"), ("All files", "*.*")]
                )
                if ruta_sel:
                    cookie_path = ruta_sel
                    lbl_cookies.config(text=f"Cookies: {os.path.basename(cookie_path)}")
                    # Reintentar con las cookies seleccionadas
                    opciones2 = obtener_opciones(cookie_path)
                    try:
                        with yt_dlp.YoutubeDL(opciones2) as ydl2:
                            ydl2.download([entrada_url.get().strip()])
                        messagebox.showinfo("Éxito", f"Descarga completada en:\n{ruta_final}")
                        progress_var.set(0)
                        progress_label.config(text="")
                        return
                    except Exception as e2:
                        messagebox.showerror("Error al reintentar con cookies", str(e2))
                        return
                else:
                    messagebox.showinfo("Cancelado", "No se seleccionó cookies.txt. No se pudo descargar el video restringido.")
                    return
            else:
                messagebox.showinfo("No se descargó", "El video requiere autenticación. Si cambias de opinión, adjunta cookies y vuelve a intentar.")
                return
        else:
            # Error distinto: mostrarlo
            messagebox.showerror("Error al descargar", str(e))
            return

# ----- Interfaz Tkinter -----
ventana = tk.Tk()
ventana.title("YouTube Downloader (Adjuntar cookies opcional)")
ventana.geometry("640x380")

tk.Label(ventana, text="URL de YouTube:", font=("Arial", 12)).pack(pady=8)
entrada_url = tk.Entry(ventana, width=80)
entrada_url.pack(pady=4)
entrada_url.bind("<FocusOut>", cargar_resoluciones)
entrada_url.bind("<Return>", cargar_resoluciones)

frame_botones = tk.Frame(ventana)
frame_botones.pack(pady=8)

btn_adjuntar = tk.Button(frame_botones, text="Adjuntar cookies.txt", command=adjuntar_cookies)
btn_adjuntar.grid(row=0, column=0, padx=6)

lbl_cookies = tk.Label(frame_botones, text="Cookies: (no adjuntadas)")
lbl_cookies.grid(row=0, column=1, padx=6)

btn_obtener = tk.Button(frame_botones, text="Obtener resoluciones", bg="#4da6ff", fg="white", command=cargar_resoluciones)
btn_obtener.grid(row=0, column=2, padx=6)

tk.Label(ventana, text="Selecciona resolución:", font=("Arial", 12)).pack(pady=6)
combo_res = ttk.Combobox(ventana, state="readonly", width=30)
combo_res.pack(pady=4)

tk.Button(ventana, text="Descargar Video", font=("Arial", 12), bg="green", fg="white", command=descargar_video).pack(pady=10)

# Barra de progreso
progress_var = tk.IntVar()
progressbar = ttk.Progressbar(ventana, maximum=100, variable=progress_var, length=560)
progressbar.pack(pady=8)
progress_label = tk.Label(ventana, text="")
progress_label.pack()

ventana.mainloop()
