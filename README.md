# Presupuesto Henrricson

Aplicación web (PWA) para elaborar presupuestos y Análisis de Precios Unitarios (APU)
de subestaciones y líneas eléctricas de alta, media y baja tensión. Administra
catálogos únicos de materiales, mano de obra, equipos y transporte; construye
actividades/APU enlazadas a esos catálogos; y genera presupuestos con AIU e IVA,
exportables a Excel (.xlsx) con hojas de APU, tablas maestras y resumen.

La interfaz web vive en [`app/`](app/) y consulta una API local SQLite. Los datos
operativos están separados del código en [`data/app.db`](data/app.db).

## Ejecutar en local

En Windows, doble clic en `INICIAR_PRESUPUESTO_HENRRICSON.ps1`, o desde una terminal
en esta carpeta:

```bash
python server.py
```

Luego abrir http://127.0.0.1:8765/

## Publicación en GitHub Pages

El repositorio incluye un flujo de trabajo en
[`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml) que publica
automáticamente la carpeta `app/` en GitHub Pages con cada `push` a la rama `main`.

Para activarlo:

1. Sube el proyecto a un repositorio de GitHub (rama `main`).
2. En el repositorio: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. El sitio queda disponible en `https://<usuario>.github.io/<repositorio>/`.

## Estructura

- `app/` — interfaz web.
- `backend/` — configuración, conexión SQLite y servicios.
- `data/` — base SQLite, importaciones, exportaciones y respaldos.
- `build_expediente.py` — genera el PDF del expediente técnico en `data/exports/`.
