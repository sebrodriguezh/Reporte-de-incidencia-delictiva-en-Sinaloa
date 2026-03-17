# Detenciones Dataset

Aplicación en Dash para explorar los operativos, detenciones de personas y aseguramientos presentados por el Gabinete de Seguridad en conferencias matutinas.

## Estructura del proyecto

```text
detenciones_dataset/
├── app.py
├── config.py
├── assets/
├── components/
├── data/
├── layouts/
├── processing/
├── plotly-cloud.toml
└── requirements.txt
```

## Requisitos

- Python 3.9 o superior
- Dependencias del stack geoespacial necesarias para `geopandas`

## Instalación local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Despliegue

El proyecto ya expone `server` en `app.py`, por lo que puede desplegarse en plataformas que ejecutan WSGI, por ejemplo con:

```bash
gunicorn app:server
```

Si vas a usar Plotly Cloud, el archivo `plotly-cloud.toml` ya está incluido en el repositorio.

Despliegue activo en Plotly:

- https://a99d28fb-5aca-4020-b5aa-3f341258e4bc.plotly.app/

## Limpieza y actualización de datos

El script de limpieza se ejecuta de forma explícita:

```bash
python processing/cleaning.py
```

Esto sobrescribe los archivos limpios dentro del directorio `data/`.
