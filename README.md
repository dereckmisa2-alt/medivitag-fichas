# Fichas digitales MediviTag (QR)

Archivos:
- `fichas.json`: los datos. Para añadir un medicamento, copie una ficha, cambie `id` (sin espacios ni acentos) y el texto, y actualice `actualizado`.
- `index.html`: la página. Lee `fichas.json` y muestra la ficha según la URL.

URL de cada ficha (lo que va dentro del QR):
    https://<sitio>/?m=<id>      ejemplo: ?m=insulina-rapida
Sin `?m=` muestra la lista de todas las fichas. Si el id no existe, muestra la lista con aviso.

IDs actuales: insulina-rapida, insulina-nph, insulina-prolongada, vacuna-influenza,
vacuna-hepatitis-b, vacuna-td, vacuna-srp, vacuna-neumococo, vacuna-vph

Alojamiento gratuito (sin APIs de Claude): GitHub Pages o Netlify. Basta subir estos dos
archivos; el JSON se sirve como archivo estático y se edita sin tocar la página.

Probar en la computadora: en esta carpeta ejecutar `python3 -m http.server` y abrir
http://localhost:8000/?m=insulina-rapida (abrir el archivo con doble clic no carga el JSON).

IMPORTANTE: el contenido es un BORRADOR. Debe revisarlo personal de salud antes de imprimir QR.
Para quitar el aviso amarillo, borre el campo `estado_contenido` del JSON.

Respaldo dentro de la página: index.html lleva una copia de fichas.json, así la ficha carga aunque
falle la descarga del JSON (red lenta, lector de QR con navegador limitado o archivo abierto sin servidor).
Después de editar fichas.json ejecute `python3 embed.py` para actualizar esa copia.
