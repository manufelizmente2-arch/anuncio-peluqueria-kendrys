# Subida de vídeos a YouTube

Script para subir vídeos al canal de YouTube usando la YouTube Data API v3.

## Requisitos previos

1. Un proyecto en [Google Cloud Console](https://console.cloud.google.com/) con la **YouTube Data API v3** habilitada.
2. Credenciales OAuth de tipo "Aplicación de escritorio" descargadas como `client_secret.json` y colocadas en esta carpeta (**no lo subas nunca a git**, ya está en `.gitignore`).
3. Python 3.8+.

## Instalación

```bash
pip install -r requirements.txt
```

## Primera ejecución (autenticación)

```bash
python youtube_upload.py --file video_prueba.mp4 --title "Prueba" --privacy private
```

- Se abrirá tu navegador para el login OAuth: inicia sesión con la cuenta de Google donde creaste el canal.
- Se generará `token.pickle` guardando la sesión para no repetir el login en próximas ejecuciones.
- **Ejecuta esto en tu propio ordenador** (no en un entorno remoto/headless), porque necesita abrir un navegador local para completar el login.

## Uso

```bash
python youtube_upload.py \
  --file ruta/al/video.mp4 \
  --title "Título del vídeo" \
  --description "Descripción" \
  --tags "peluqueria,corte,estilo" \
  --category 22 \
  --privacy private
```

Prueba siempre primero con `--privacy private` antes de publicar nada en público.

## Solución de problemas

- **`access_denied` al hacer login**: tu cuenta de Google no está en la lista de "usuarios de prueba" de la pantalla de consentimiento OAuth. Ve a Google Cloud Console → APIs y servicios → Pantalla de consentimiento OAuth → "Usuarios de prueba" y añade tu cuenta (mientras la app esté en modo "Testing"/no publicada).
- **Error de scope / `insufficient permissions`**: borra `token.pickle` y vuelve a autenticarte; asegúrate de que la pantalla de consentimiento tiene el scope `youtube.upload` añadido y de que aceptaste todos los permisos en el navegador.
- **`quotaExceeded`**: la cuota por defecto es de 10.000 unidades/día y cada subida de vídeo consume ~1.600 unidades (puedes subir varios al día, pero automatizar decenas seguidas la agota). Puedes solicitar más cuota desde Google Cloud Console → APIs y servicios → YouTube Data API v3 → Cuotas.
- **`invalid_client` o `redirect_uri_mismatch`**: revisa que las credenciales OAuth sean de tipo "Aplicación de escritorio" (no "Web") en Google Cloud Console.
