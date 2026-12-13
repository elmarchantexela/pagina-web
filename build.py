"""Genera index.html y catalogo.html de El Marchante a partir de plantilla.json,
contenido.json (destacados y categorías) y catalogo.json (productos de MyPOSoft con foto)."""
import json, html, re
from urllib.parse import quote

BASE = __file__.rsplit('/', 1)[0]
tpl = json.load(open(f'{BASE}/plantilla.json', encoding='utf-8'))
data = json.load(open(f'{BASE}/contenido.json', encoding='utf-8'))
cat_data = json.load(open(f'{BASE}/catalogo.json', encoding='utf-8'))
TEL = data['whatsapp']

def wa(t):
    return f'https://wa.me/{TEL}?text=' + quote(t)

def fill(t, prefix, obj):
    def rep(m):
        return html.escape(str(obj.get(m.group(1), '')), quote=True)
    return re.sub(r'\{\{\s*' + prefix + r'\.(\w+)\s*\}\}', rep, t)

def wa_links(out):
    out = out.replace('{{waGeneral}}', wa('Hola, quiero información de El Marchante.'))
    out = out.replace('{{waCatalogo}}', wa('Hola, ¿me pueden mandar el catálogo?'))
    out = out.replace('{{waMayoreo}}', wa('Hola, quiero cotizar al por mayor.'))
    assert '{{' not in out, re.findall(r'\{\{[^}]*\}\}', out)[:5]
    return out

def pedir(p):
    return wa(f"Hola, me interesa: {p['name']} ({p['price']}). ¿Tienen existencia?")

# --- index.html ---
prods = []
for p in data['productos']:
    p = dict(p, wa=pedir(p))
    card = tpl['product'].replace('{{TAG}}', fill(tpl['tag'], 'p', p) if p.get('tag') else '')
    prods.append(fill(card, 'p', p))
cats = [fill(tpl['cat'], 'c', dict(c, wa=wa(f"Hola, quiero ver productos de {c['name']}.")))
        for c in data['categorias']]

out = tpl['page'].replace('{{PRODUCTS}}', ''.join(prods)).replace('{{CATS}}', ''.join(cats))
out = wa_links(out)
open(f'{BASE}/index.html', 'w', encoding='utf-8').write(out)
print('index.html generado:', len(out), 'bytes')

# --- catalogo.html ---
page = tpl['page']
head_end = page.index('</header>') + len('</header>\n')
tail_start = page.index('<section style="border-top')
top = page[:head_end]
# Enlaces del menú apuntan a la página principal
top = top.replace('href="#"', 'href="index.html"').replace('href="#', 'href="index.html#')
top = top.replace('color: #B3261E; font-weight: 600">Navidad', 'text-decoration: none">Navidad')
top = top.replace('href="catalogo.html" style="text-decoration: none">Catálogo',
                  'href="catalogo.html" style="text-decoration: none; color: #B3261E; font-weight: 600">Catálogo')
for a, b in [
    ('<title>El Marchante Almacén · Artículos navideños, regalos y juguetes en Xela</title>',
     '<title>Catálogo · El Marchante Almacén · Juguetes, deportes y hogar en Xela</title>'),
    ('<link rel="canonical" href="https://elmarchantexela.com/">',
     '<link rel="canonical" href="https://elmarchantexela.com/catalogo.html">'),
    ('<meta property="og:url" content="https://elmarchantexela.com/">',
     '<meta property="og:url" content="https://elmarchantexela.com/catalogo.html">'),
    ('<meta property="og:title" content="El Marchante Almacén · Quetzaltenango">',
     '<meta property="og:title" content="Catálogo · El Marchante Almacén">'),
]:
    assert a in top, a
    top = top.replace(a, b)
tail = page[tail_start:].replace('href="#', 'href="index.html#')

foto = cat_data['foto']
cprods = [fill(tpl['product_foto'], 'p', dict(p, wa=pedir(p), img=foto.replace('{id}', p['id'])))
          for p in cat_data['productos']]
filtros = [fill(tpl['filtro'], 'f', {'name': n, 'on': 'true' if n == 'Todos' else 'false'})
           for n in ['Todos'] + cat_data['categorias']]
body = tpl['catalogo'].replace('{{PRODUCTS}}', ''.join(cprods)).replace('{{FILTROS}}', ''.join(filtros))
cat_out = wa_links(top + '\n' + body + '\n' + tail)
open(f'{BASE}/catalogo.html', 'w', encoding='utf-8').write(cat_out)
print('catalogo.html generado:', len(cat_out), 'bytes,', len(cprods), 'productos')
