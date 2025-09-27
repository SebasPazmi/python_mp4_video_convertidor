🎥 YouTube MP4 Downloader

Este proyecto es una herramienta fácil de usar para descargar videos completos de YouTube (audio + video) en formato MP4, con opción de seleccionar resolución, ver tamaño estimado y soporte para videos restringidos mediante cookies.txt.

El objetivo es que sea portátil: no requiere instalar Python, y puede funcionar en cualquier PC con Windows.

🚀 Cómo usar
Usar el programa desde el .exe (recomendado)

1) Descomprime el archivo proporcionado con el .exe.

2) Ejecuta el archivo mp4.exe.

3) Ingresa la URL del video de YouTube en el campo correspondiente.

4) Haz clic en "Obtener resoluciones".

5) Selecciona la calidad deseada (desde la más baja hasta la más alta disponible).

6) Presiona "Descargar Video".

7) El video se guardará automáticamente en la carpeta Descargas del sistema.

💡 Si el video tiene restricción de edad o acceso privado, el programa solicitará que adjuntes un archivo cookies.txt válido.

🍪 Uso de cookies.txt

Algunos videos requieren autenticación (por ejemplo: contenido con restricción de edad o privado).
Para ello, debes exportar tus cookies desde tu navegador:

1) Instala la extensión Get cookies.txt LOCALLY en tu navegador (de preferencia Google Chrome).
2) Ve a YouTube y haz login.
3) Exporta tus cookies en formato Netscape dando clic en "Export All".
4) Guarda el archivo como cookies.txt.
5) Colócalo en la misma carpeta que el .exe o adjúntalo cuando el programa lo solicite.

⚠️ Las cookies expiran con el tiempo, por lo que deberás renovarlas si dejan de funcionar.


Usar como script Python
1) Asegúrate de tener Python instalado (versión 3.10 o superior).
2) Instala las dependencias:
pip install yt-dlp
pip install tkinter
3) Ejecuta:
python mp4.py

📌 Notas importantes

No compartas tu archivo cookies.txt, ya que contiene información privada de tu cuenta.
- El programa no es oficial de YouTube. Úsalo bajo tu responsabilidad.
- Si un video ya existe en la carpeta de descargas, el programa creará una copia con sufijo (1), (2), etc.
- La calidad disponible depende de cada video.
- Videos en listas de reproducción se pueden descargar uno por uno; el programa pedirá la URL del video específico.

🔧 Cómo crear tu propio .exe (opcional)

Si deseas modificar el código y crear tu propio ejecutable:

1) Instala PyInstaller:
pip install pyinstaller

2) Ejecuta:
pyinstaller --noconfirm --onefile --windowed --add-binary "ffmpeg.exe;." mp4.py

Esto generará mp4.exe dentro de la carpeta dist/.

⚠ Licencia y uso

Este proyecto es de uso personal y educativo. No nos hacemos responsables del uso indebido de la herramienta.
Asegúrate de cumplir las leyes y términos de uso de YouTube.


*** ESTE PROYECTO FUE REALIZADO POR MI: SebasPazmi: https://github.com/SebasPazmi ***
