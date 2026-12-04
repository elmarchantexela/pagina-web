"""Genera index.html de El Marchante a partir de plantilla.json y contenido.json."""
import json, html, re
from urllib.parse import quote

BASE = __file__.rsplit('/', 1)[0]
tpl = json.load(open(f'{BASE}/plantilla.json', encoding='utf-8'))
data = json.load(open(f'{BASE}/contenido.json', encoding='utf-8'))
TEL = data['whatsapp']

def wa(t):
    return f'https://wa.me/{TEL}?text=' + quote(t)

def fill(t, prefix, obj):
    def rep(m):
        return html.escape(str(obj.get(m.group(1), '')), quote=True)
    return re.sub(r'\{\{\s*' + prefix + r'\.(\w+)\s*\}\}', rep, t)

prods = []
for p in data['productos']:
    p = dict(p, wa=wa(f"Hola, me interesa: {p['name']} ({p['price']}). ¿Tienen existencia?"))
    card = tpl['product'].replace('{{TAG}}', fill(tpl['tag'], 'p', p) if p.get('tag') else '')
    prods.append(fill(card, 'p', p))
cats = [fill(tpl['cat'], 'c', dict(c, wa=wa(f"Hola, quiero ver productos de {c['name']}.")))
        for c in data['categorias']]

out = tpl['page'].replace('{{PRODUCTS}}', ''.join(prods)).replace('{{CATS}}', ''.join(cats))
out = out.replace('{{waGeneral}}', wa('Hola, quiero información de El Marchante.'))
out = out.replace('{{waCatalogo}}', wa('Hola, ¿me pueden mandar el catálogo?'))
out = out.replace('{{waMayoreo}}', wa('Hola, quiero cotizar al por mayor.'))
assert '{{' not in out, re.findall(r'\{\{[^}]*\}\}', out)[:5]
open(f'{BASE}/index.html', 'w', encoding='utf-8').write(out)
print('index.html generado:', len(out), 'bytes')
