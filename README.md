# ¿Fin del Mundo Cuándo? v2

Boletín de lo que los mercados de predicción apuestan sobre guerras, armas nucleares y otras catástrofes. Los números vienen de Polymarket; el sitio es estático y cuesta $0.

- `scripts/config.py`: tus listas (sectores, países, fijados, vetados, reloj, "Mientras tanto", fuentes de titulares, lista de lectura).
- `scripts/build.py`: descarga, filtra y escribe `site/data.json`.
- `site/index.html`: la página.
- `data/glosario.json`: las explicaciones de los botones amarillos (quién es quién, dónde queda cada lugar, qué significa cada palabra). Es texto editorial: se corrige ahí. Las notas de cada sector están en `SECTOR_NOTAS`, en `scripts/config.py`.
- `data/titulos.json`: títulos en español escritos a mano. Mandan sobre los del modelo; ahí se corrige una mala traducción.
- `site/lenguas.json`: traducciones de la interfaz. El español va en `index.html`; lo que falte en una lengua sale en español.
- `.github/workflows/publicar.yml`: corre cada 3 horas y publica en GitHub Pages.

Local: `python3 scripts/build.py && python3 -m http.server -d site 8000`

No es asesoría ni invitación a apostar. Creado por Adrián Roffiel.
