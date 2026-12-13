"""Piezas comunes de los conectores de Optimus Global.

Modelo común (una fila por punto de carga / EVSE):
    pais, evse_id, sitio_id, sitio_nombre, operador, lat, lon, ciudad,
    kw, corriente (AC/DC), conectores, n_puntos, precio, actualizado

Estados normalizados (mismo código que el monitor de Chile):
    0 disponible · 1 ocupado · 2 desconocido / sin comunicación · 3 fuera de servicio
"""
import gzip
import io
import json
import time

import pandas as pd
import requests

UA = {"User-Agent": "optimus-global-datos/1.0 (+https://github.com/diland9/optimus-global-datos)",
      "Accept-Encoding": "gzip", "Digitraffic-User": "optimus-global-datos/1.0"}

COLUMNAS = ["pais", "evse_id", "sitio_id", "sitio_nombre", "operador", "lat", "lon", "ciudad",
            "kw", "corriente", "conectores", "n_puntos", "precio", "actualizado"]

# OCPI 2.2 (Países Bajos, Finlandia y otros NAP europeos)
OCPI = {"AVAILABLE": 0, "CHARGING": 1, "BLOCKED": 1, "RESERVED": 1,
        "UNKNOWN": 2, "OUTOFORDER": 3, "INOPERATIVE": 3}  # PLANNED / REMOVED se omiten


def get(url, intentos=4, timeout=300, headers=None, **kw):
    h = {**UA, **(headers or {})}
    for i in range(intentos):
        try:
            r = requests.get(url, headers=h, timeout=timeout, **kw)
            r.raise_for_status()
            return r
        except Exception:
            if i == intentos - 1:
                raise
            time.sleep(10 * (i + 1))


def json_url(url, **kw):
    b = get(url, **kw).content
    if b[:2] == b"\x1f\x8b":
        b = gzip.decompress(b)
    return json.loads(b)


def csv_url(url, **kw):
    return pd.read_csv(io.BytesIO(get(url, **kw).content), low_memory=False)


def tabla(filas, pais):
    df = pd.DataFrame(filas)
    for c in COLUMNAS:
        if c not in df:
            df[c] = None
    df["pais"] = df["pais"].fillna(pais)
    df = df[COLUMNAS]
    for c in ("lat", "lon", "kw"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["n_puntos"] = pd.to_numeric(df["n_puntos"], errors="coerce").fillna(1).astype(int)
    for c in ("evse_id", "sitio_id", "sitio_nombre", "operador", "ciudad", "corriente", "conectores", "precio", "actualizado"):
        df[c] = df[c].astype("string")
    return df.drop_duplicates("evse_id")


def corriente(power_type):
    p = (power_type or "").upper()
    return "DC" if p.startswith("DC") else ("AC" if p.startswith("AC") else None)
