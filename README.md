# Página web de El Marchante Almacén

- `contenido.json`: productos destacados y categorías (se actualiza cada semana).
- `catalogo.json`: productos de MyPOSoft que tienen foto (página `catalogo.html`). La foto se toma de MyPOSoft por su id.
- `plantilla.json`: diseño de la página.
- `build.py`: genera `index.html` y `catalogo.html` (`python3 build.py`).
- Publicación: Cloudflare Pages, carpeta raíz, sin comando de compilación.
