"""Genera las páginas de las fichas MediviTag a partir de fichas.json.

Cada ficha queda como una página HTML fija, sin JavaScript ni descargas extra,
para que abra en cualquier celular (incluido el lector de QR del iPhone).

Uso (en esta carpeta):  python3 build.py
Crea:  index.html (lista)  y  <id>/index.html (una por ficha)
"""
import json, html, pathlib

BASE = pathlib.Path(__file__).parent
D = json.load(open(BASE / 'fichas.json', encoding='utf-8'))
CSS = (BASE / 'estilos.css').read_text(encoding='utf-8')
INICIO = D.get('enlaces', {}).get('inicio', 'https://dereckmisa2-alt.github.io/medivitag/')
MANUAL = D.get('enlaces', {}).get('manual', INICIO + 'manual-medivitag.pdf')
C = D.get('contacto', {})
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
         'septiembre', 'octubre', 'noviembre', 'diciembre']
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
        "%3Crect width='64' height='64' rx='14' fill='%230b6e8a'/%3E%3Cpath d='M18 46V18h7l7 14 7-14h7v28h-6V29l-6 12h-4l-6-12v17z' fill='white'/%3E%3C/svg%3E")


def e(x):
    return html.escape(str(x if x is not None else ''))


def ul(items, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<ul{c}>' + ''.join(f'<li>{e(i)}</li>' for i in items or []) + '</ul>'


def ol(items):
    return '<ol>' + ''.join(f'<li>{e(i)}</li>' for i in items or []) + '</ol>'


def fecha(iso):
    try:
        a, m, d = str(iso).split('-')
        return f'{int(d)} de {MESES[int(m) - 1]} de {a}'
    except Exception:
        return e(iso)


def sec(id_, title, body, cls=''):
    return f'<section class="card {cls}" id="{id_}"><h2>{title}</h2>{body}</section>'


def fuentes():
    items = []
    for s in D.get('fuentes', []):
        items.append(f'<li><a href="{e(s["url"])}" rel="noopener">{e(s["nombre"])}</a></li>' if s.get('url')
                     else f'<li>{e(s["nombre"])}</li>')
    return sec('fuentes', 'Fuentes', '<ul class="src">' + ''.join(items) + '</ul>') if items else ''


def page(title, desc, body, raiz, head_extra=''):
    todas = raiz or './'
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0b6e8a">
<link rel="icon" href="{ICON}">
{head_extra}<style>
{CSS}</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <a class="logo" href="{INICIO}" aria-label="MediviTag, página principal"><svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="currentColor"/><path d="M18 46V18h7l7 14 7-14h7v28h-6V29l-6 12h-4l-6-12v17z" fill="#fff"/></svg>MediviTag</a>
    <a class="top-link" href="{todas}">Todas las fichas</a>
  </header>
  <main>
{body}
  </main>
  <footer>
    <a href="{INICIO}">Página principal</a> ·
    <a href="{MANUAL}">Manual de usuario (PDF)</a><br>
    Equipo MediviTag · <a href="tel:+52{C.get('telefono','').replace(' ','')}">{e(C.get('telefono'))}</a> · <a href="mailto:{e(C.get('correo'))}">{e(C.get('correo'))}</a>
  </footer>
</div>
</body>
</html>
'''


def ficha(f):
    z = D.get('zonas', {})
    zonas = ''.join(
        f'<div class="zona"><strong>{e(z[k]["nombre"])}</strong>{e(z[k]["significa"])}'
        f'<div class="no">No haga esto: {e(z[k]["no_hacer"])}</div></div>'
        for k in ['calor', 'frio', 'humedad', 'varias'] if k in z)
    al = D.get('alarma_por_grupo', {}).get(f['grupo'])
    h = []
    if D.get('estado_contenido'):
        h.append(f'<div class="draft">{e(D["estado_contenido"])}</div>')
    r = f['rango']
    h.append(f'<section class="card"><div class="eyebrow">{e(f["grupo"])}</div><h1>{e(f["nombre"])}</h1>'
             + (f'<div class="muted">{e(f["ejemplos"])}</div>' if f.get('ejemplos') else '')
             + f'<div class="range"><b>{e(r["min"])} a {e(r["max"])} {e(r["unidad"])}</b><span>Consérvelo en el refrigerador</span></div>'
             + f'<div class="meta"><div><small>Lote</small><b>{e(f.get("lote","—"))}</b></div>'
             + f'<div><small>Caducidad</small><b>{e(f.get("caducidad","—"))}</b></div></div></section>')
    h.append('<section class="card check" data-revisar><h2>Revise su etiqueta MediviTag</h2>'
             '<p>¿Cambió alguna zona? (barra roja, grumos o tarjeta de humedad de otro color)</p>'
             '<div class="btns"><a class="btn no" href="#cuidados">No, todo normal<span>Ver cuidados</span></a>'
             '<a class="btn si" href="#si-activa">Sí cambió<span>Qué hacer ahora</span></a></div></section>')
    nav = [('uso', 'Para qué sirve'), ('a-quien', 'A quién sí'), ('no-aplicar', 'A quién no'), ('cuando', 'Cuándo'),
           ('cuidados', 'Cuidados'), ('si-activa', 'Si se activa'), ('zonas', 'Zonas')] + ([('alarma', 'Alarma')] if al else [])
    h.append('<nav class="jump" aria-label="Secciones de la ficha">' + ''.join(f'<a href="#{i}">{t}</a>' for i, t in nav) + '</nav>')
    if f.get('uso'): h.append(sec('uso', 'Para qué sirve', f'<p>{e(f["uso"])}</p>'))
    if f.get('a_quien'): h.append(sec('a-quien', 'A quién se aplica', ul(f['a_quien'])))
    if f.get('no_aplicar'): h.append(sec('no-aplicar', 'A quién no se debe aplicar', ul(f['no_aplicar'], 'no-list')))
    if f.get('cuando'): h.append(sec('cuando', 'Cuándo y en qué casos', ul(f['cuando']) +
                                     '<p class="muted" style="margin:10px 0 0">La decisión final de aplicar o no la toma el personal de salud.</p>'))
    h.append(sec('cuidados', 'Cuidados y conservación', ul(f['cuidados'])))
    h.append(sec('si-activa', 'Si se activa una zona de la etiqueta',
                 '<p class="stop">ALTO: no lo use todavía.</p>' + ol(D['pasos_si_se_activa'])
                 + (f'<div class="note">{e(f["nota_zonas"])}</div>' if f.get('nota_zonas') else ''), 'alert'))
    h.append(sec('zonas', 'Qué significa cada zona', zonas))
    if al:
        body = (ul(al.get('normal')) if al.get('normal') else '') + ul(al['urgente'], 'no-list') + '<a class="tel" href="tel:911">Llamar al 911</a>'
        h.append(sec('alarma', e(al['titulo']), body, 'urgent'))
    h.append(fuentes())
    h.append(f'<p class="muted">Ficha actualizada el {fecha(f.get("actualizado") or D.get("actualizado"))}. {e(D.get("aviso"))}</p>')
    return page(f'{f["nombre"]} · MediviTag',
                f'Ficha MediviTag: {f["nombre"]}. Conservar de 2 a 8 °C.', '\n'.join(h), '../')


def lista():
    grupos = {}
    for f in D['fichas']:
        grupos.setdefault(f['grupo'], []).append(f)
    h = []
    if D.get('estado_contenido'):
        h.append(f'<div class="draft">{e(D["estado_contenido"])}</div>')
    h.append('<section class="card"><h1>Fichas de medicamentos</h1><p class="muted">Elija el tipo de medicamento. '
             'Cada etiqueta MediviTag abre directamente su ficha con el código QR.</p></section>')
    for g, fs in grupos.items():
        h.append(f'<section class="card"><h2>{e(g)}</h2><div class="list">' + ''.join(
            f'<a href="{e(f["id"])}/">{e(f["nombre"])}<span>{e(f.get("ejemplos", ""))}</span></a>' for f in fs) + '</div></section>')
    h.append(fuentes())
    # Compatibilidad con los QR anteriores (?m=<id>): lleva a la página fija de la ficha.
    # Si el navegador no ejecuta JavaScript, se queda en esta lista, que también funciona.
    ids = '|'.join(f['id'] for f in D['fichas'])
    redir = ('<script>(function(){var m=/[?&]m=([a-z0-9-]+)/i.exec(location.search);'
             f'if(m&&/^({ids})$/.test(m[1].toLowerCase()))location.replace(m[1].toLowerCase()+"/");}})();</script>\n')
    return page('Fichas de medicamentos · MediviTag', 'Fichas digitales de los medicamentos con etiqueta MediviTag.',
                '\n'.join(h), '', head_extra=redir)


(BASE / 'index.html').write_text(lista(), encoding='utf-8')
for f in D['fichas']:
    (BASE / f['id']).mkdir(exist_ok=True)
    (BASE / f['id'] / 'index.html').write_text(ficha(f), encoding='utf-8')
print('ok:', len(D['fichas']), 'fichas')
