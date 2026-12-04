"""Copia fichas.json dentro de index.html (respaldo por si la descarga falla).
Ejecutar después de editar fichas.json:  python3 embed.py"""
import json, re, pathlib
d = pathlib.Path(__file__).parent
data = json.dumps(json.load(open(d/'fichas.json', encoding='utf-8')), ensure_ascii=False).replace('</', '<\\/')
html = (d/'index.html').read_text(encoding='utf-8')
html = re.sub(r'<!--DATOS-->.*?<!--/DATOS-->', lambda m: '<!--DATOS-->'+data+'<!--/DATOS-->', html, flags=re.S)
(d/'index.html').write_text(html, encoding='utf-8')
print('ok')
