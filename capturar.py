#!/usr/bin/env python3
"""
Optimus Global: captura de redes públicas de carga desde fuentes oficiales abiertas.

    python capturar.py estatico [PAISES...]   inventario de puntos (1 vez al día)
    python capturar.py estados  [PAISES...]   estado de cada punto (cada ~10 min)

Dónde se guarda:
  - GitHub Releases del repositorio, una release por mes (tag datos-AAAA-MM):
        <PAIS>_puntos_<AAAA-MM-DD>.parquet   inventario del día (modelo común)
        <PAIS>_estados_<AAAA-MM-DD>.parquet  estados del día: la primera captura completa
                                             y luego solo los cambios (ts, evse_id, estado)
        <PAIS>_red_<AAAA-MM-DD>.csv          totales de la red en cada captura
  - resumen/<PAIS>.json en el repositorio: cifras del último inventario y estado.
Con OG_LOCAL=<carpeta> todo se escribe en esa carpeta (pruebas, sin GitHub).
Fechas y horas en UTC.
"""
import importlib
import json
import os
import subprocess
import sys
import tempfile
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
PAISES = ["FR", "NL", "CH", "FI", "CL", "DE", "US"]
# Alemania tiene su propio workflow (estados-de.yml): su API limita las consultas masivas
PAISES_ESTADOS = ["FR", "NL", "CH", "FI", "CL"]
LOCAL = os.environ.get("OG_LOCAL")
TMP = Path(tempfile.mkdtemp())
NOM = ["disponible", "ocupado", "desconocido", "fuera_servicio"]


def modulo(p):
    return importlib.import_module(f"og.paises.{p.lower()}")


# ------------------------------------------------------------ almacenamiento
def _tag(fecha):
    return f"datos-{fecha[:7]}"


def bajar(nombre, fecha):
    """Devuelve la ruta local del archivo guardado, o None si no existe."""
    if LOCAL:
        p = Path(LOCAL) / _tag(fecha) / nombre
        return p if p.exists() else None
    r = subprocess.run(["gh", "release", "download", _tag(fecha), "-p", nombre, "-D", str(TMP), "--clobber"],
                       capture_output=True, text=True)
    return TMP / nombre if r.returncode == 0 and (TMP / nombre).exists() else None


def subir(ruta, fecha):
    if LOCAL:
        d = Path(LOCAL) / _tag(fecha)
        d.mkdir(parents=True, exist_ok=True)
        os.replace(ruta, d / Path(ruta).name)
        return
    tag = _tag(fecha)
    if subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode != 0:
        subprocess.run(["gh", "release", "create", tag, "-t", f"Datos {tag[6:]}",
                        "-n", "Capturas de Optimus Global de este mes. Ver README para el formato."],
                       check=True, capture_output=True)
    subprocess.run(["gh", "release", "upload", tag, str(ruta), "--clobber"], check=True, capture_output=True)


def guardar_resumen(p, clave, datos):
    f = RAIZ / "resumen" / f"{p}.json"
    f.parent.mkdir(exist_ok=True)
    r = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    r.update(modulo(p).INFO)
    r[clave] = datos
    f.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding="utf-8")


# ------------------------------------------------------------ inventario
def estatico(p):
    df = modulo(p).estatico()
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ruta = TMP / f"{p}_puntos_{hoy}.parquet"
    df.to_parquet(ruta, index=False, compression="zstd")
    kw = df.kw
    res = dict(fecha=hoy, filas=len(df), puntos=int(df.n_puntos.sum()), sitios=int(df.sitio_id.nunique()),
               operadores=int(df.operador.nunique()), con_kw=int(kw.notna().sum()),
               kw_total_mw=round(float(kw.fillna(0).mul(df.n_puntos).sum()) / 1000, 1),
               por_corriente=df.corriente.fillna("sin dato").value_counts().to_dict(),
               por_rango_kw={"<22": int((kw < 22).sum()), "22-49": int(kw.between(22, 49.99).sum()),
                             "50-149": int(kw.between(50, 149.99).sum()), ">=150": int((kw >= 150).sum())},
               top_operadores=df.groupby("operador").n_puntos.sum().sort_values(ascending=False).head(15).to_dict(),
               paises=df.pais.value_counts().to_dict())
    subir(ruta, hoy)
    guardar_resumen(p, "inventario", res)
    return f"{len(df):,} filas"


# ------------------------------------------------------------ estados
def estado_previo(p):
    """Último estado guardado de cada punto (archivo de hoy o, si aún no existe, el de ayer) y su hora UTC."""
    hoy = datetime.now(timezone.utc)
    for f in (hoy, hoy - timedelta(days=1)):
        fecha = f.strftime("%Y-%m-%d")
        ruta = bajar(f"{p}_estados_{fecha}.parquet", fecha)
        if ruta:
            h = pd.read_parquet(ruta)
            if len(h):
                ult = h.drop_duplicates("evse_id", keep="last").set_index("evse_id").estado
                return ult, pd.Timestamp(h.ts.max()).tz_localize("UTC").to_pydatetime()
    return None, None


def estados(p):
    m = modulo(p)
    if not m.INFO.get("dinamico"):
        return "sin estado dinámico"
    if getattr(m, "INCREMENTAL", False):
        s = m.estados(*estado_previo(p))
    else:
        s = m.estados()
    now = datetime.now(timezone.utc)
    ts, hoy = now.strftime("%Y-%m-%d %H:%M:%S"), now.strftime("%Y-%m-%d")
    nuevo = pd.DataFrame({"ts": ts, "evse_id": s.index.astype(str), "estado": s.values.astype("int8")})
    nombre = f"{p}_estados_{hoy}.parquet"
    previo = bajar(nombre, hoy)
    if previo:
        h = pd.read_parquet(previo)
        ultimo = h.drop_duplicates("evse_id", keep="last").set_index("evse_id").estado
        cambio = nuevo.estado.values != ultimo.reindex(nuevo.evse_id).values
        h = pd.concat([h, nuevo[cambio]], ignore_index=True)
        n_cambios = int(cambio.sum())
    else:
        h, n_cambios = nuevo, len(nuevo)
    ruta = TMP / nombre
    h.to_parquet(ruta, index=False, compression="zstd")
    subir(ruta, hoy)

    conteo = {f"n_{n}": int((nuevo.estado == k).sum()) for k, n in enumerate(NOM)}
    nred = f"{p}_red_{hoy}.csv"
    pr = bajar(nred, hoy)
    red = pd.read_csv(pr) if pr else pd.DataFrame()
    red = pd.concat([red, pd.DataFrame([{"ts": ts, **conteo}])], ignore_index=True)
    red.to_csv(TMP / nred, index=False)
    subir(TMP / nred, hoy)
    guardar_resumen(p, "estado", dict(ts=ts, **conteo, total=len(nuevo)))
    return f"{len(nuevo):,} puntos, {n_cambios:,} cambios"


if __name__ == "__main__":
    modo = sys.argv[1]
    paises = [x.upper() for x in sys.argv[2:]] or (PAISES if modo == "estatico" else PAISES_ESTADOS)
    fallos = 0
    for p in paises:
        try:
            print(f"{p}: {(estatico if modo == 'estatico' else estados)(p)}", flush=True)
        except Exception:
            fallos += 1
            print(f"{p}: ERROR", flush=True)
            traceback.print_exc()
    sys.exit(1 if fallos == len(paises) else 0)
