# Optimus Global · datos abiertos de carga pública

Captura automática de las redes públicas de carga de vehículos eléctricos en el mundo a partir de **fuentes oficiales abiertas**. Todo se traduce a un **modelo común**, se guarda como historia y se resume por país. Proyecto de Energy and Transport ([dilandcastro.com](https://www.dilandcastro.com)).

## Países conectados

| País | Fuente oficial | Inventario | Estado en vivo | Licencia |
|---|---|---|---|---|
| 🇫🇷 Francia | [transport.data.gouv.fr · Base nationale consolidée IRVE](https://transport.data.gouv.fr/datasets/685965d0ab901919e14a4a1b) | diario, ~182 mil puntos | cada 10 min | Licence Ouverte 2.0 (Etalab) |
| 🇳🇱 Países Bajos | [NDW · OCPI locations](https://opendata.ndw.nu/) | diario, ~220 mil puntos | cada 10 min | NDW open data |
| 🇩🇪 Alemania | [MobiData BW · OCPDB](https://mobidata-bw.de/dataset/e-ladesaulen) (Ladesäulenregister BNetzA + flujos AFIR de Mobilithek) | diario, ~279 mil puntos en ~100 mil sitios | cada 30 min, ~145 mil puntos de 14 fuentes | CC BY 4.0 / CC0 según fuente |
| 🇨🇭 Suiza | [BFE · ich-tanke-strom.ch (OICP)](https://opendata.swiss/en/dataset/ladestationen-fuer-elektroautos) | diario, ~20 mil puntos | cada 10 min | opendata.swiss, con cita |
| 🇫🇮 Finlandia | [Fintraffic · Digitraffic AFIR](https://www.digitraffic.fi/en/road-traffic/afir/) | diario, ~27 mil puntos | cada 10 min | CC BY 4.0 |
| 🇨🇱 Chile | [cargadorespublicos.cl (Ministerio de Energía y SEC)](https://cargadorespublicos.cl/) | diario, ~1.700 cargadores | cada 10 min | Datos públicos |
| 🇺🇸 EE. UU. · 🇨🇦 Canadá | [AFDC · Alt Fuel Stations API (DOE/NLR)](https://developer.nlr.gov/docs/transportation/alt-fuel-stations-v1/all/) | diario, ~99 mil estaciones (~309 mil puertos) | no publicado | Dominio público |

El catálogo completo de fuentes evaluadas en el mundo, con las que requieren clave o convenio, está en [`FUENTES.md`](FUENTES.md).

## Modelo común

Inventario: una fila por punto de carga (EVSE). En EE. UU. y Canadá es una fila por estación, y `n_puntos` indica sus puertos.

| Campo | Descripción |
|---|---|
| pais | código ISO-2 |
| evse_id | identificador del punto (eMI3 / OCPI / OICP según la fuente) |
| sitio_id, sitio_nombre | estación o ubicación |
| operador | operador declarado (CPO) |
| lat, lon, ciudad | ubicación (en Francia, `ciudad` es el código INSEE de la comuna) |
| kw | potencia máxima del punto, en kW |
| corriente | AC, DC o AC+DC |
| conectores | estándares separados por `\|` |
| n_puntos | puntos que representa la fila (1, salvo AFDC) |
| precio | tarifa en texto, si la fuente la publica |
| actualizado | última actualización informada por la fuente |

Estados normalizados, con la misma codificación que el monitor de Chile:

| Código | Estado | Origen |
|---|---|---|
| 0 | disponible | AVAILABLE · Available · en_service + libre |
| 1 | ocupado | CHARGING · BLOCKED · RESERVED · Occupied · occupe/reserve |
| 2 | desconocido | UNKNOWN · inconnu |
| 3 | fuera de servicio | OUTOFORDER · INOPERATIVE · OutOfService · hors_service |

## Dónde están los datos

En las **[Releases](../../releases)** del repositorio, una por mes (`datos-AAAA-MM`):

- `<PAIS>_puntos_<AAAA-MM-DD>.parquet`: el inventario del día.
- `<PAIS>_estados_<AAAA-MM-DD>.parquet`: los estados del día, con columnas `ts`, `evse_id` y `estado`. La primera captura del día viene completa y después solo los cambios, así que para saber el estado de un punto a una hora dada se toma su último registro anterior.
- `<PAIS>_red_<AAAA-MM-DD>.csv`: el total de puntos de la red en cada estado, captura por captura.

Las horas están en UTC. La carpeta [`resumen/`](resumen) tiene las cifras del último inventario y del último estado de cada país.

```python
import pandas as pd
e = pd.read_parquet("NL_estados_2026-12-13.parquet")
a_las_18 = e[e.ts <= "2026-12-13 17:00:00"].drop_duplicates("evse_id", keep="last")
print(a_las_18.estado.value_counts())
```

## Cómo funciona

- `capturar.py estados` corre cada 10 minutos en GitHub Actions ([estados.yml](.github/workflows/estados.yml)). Alemania tarda unos 6 minutos y tiene su propio workflow cada 30 minutos ([estados-de.yml](.github/workflows/estados-de.yml)).
- `capturar.py estatico` corre una vez al día ([inventario.yml](.github/workflows/inventario.yml)).
- Cada país es un módulo en `og/paises/<pais>.py` con dos funciones: `estatico()` devuelve el inventario en el modelo común y `estados()` devuelve una serie `evse_id → código`.
- Para agregar un país basta con escribir su módulo y sumarlo a `PAISES` en `capturar.py`.
- Para hacer pruebas sin GitHub: `OG_LOCAL=carpeta python capturar.py estados FR`.

## Advertencias

- El estado lo declara cada operador. "Desconocido" suele indicar que el equipo no está conectado a la plataforma, no que esté en falla.
- La potencia es la nominal declarada; en Francia algunos operadores la informan en W y se convierte cuando supera 2.000.
- En Alemania, OCPDB une varias fuentes y puede haber puntos repetidos entre el registro de la BNetzA y los flujos de los operadores; conviene deduplicar por coordenadas antes de contar.
- La cobertura dinámica no es total: en Francia, cerca de 125 mil de los 182 mil puntos tienen estado.
- El GitHub cron no es exacto: las capturas pueden atrasarse o saltarse en horas de alta demanda.

## Cita

Elaboración Energy and Transport a partir de las fuentes oficiales de cada país indicadas arriba, bajo sus respectivas licencias.
