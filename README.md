# ¿Fin del Mundo Cuándo? v2

Boletín de lo que los mercados de predicción apuestan sobre guerras, armas nucleares y otras catástrofes. Los números vienen de Polymarket; el sitio es estático y cuesta $0.

- `scripts/config.py`: tus listas (sectores, países, fijados, vetados, reloj, "Mientras tanto").
- `scripts/build.py`: descarga, filtra y escribe `site/data.json`.
- `site/index.html`: la página.
- `.github/workflows/publicar.yml`: corre cada 3 horas y publica en GitHub Pages.

Local: `python3 scripts/build.py && python3 -m http.server -d site 8000`

No es asesoría ni invitación a apostar. Creado por Adrián Roffiel.
