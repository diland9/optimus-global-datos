"""Alemania: MobiData BW · OCPDB (Ministerio de Transporte de Baden-Württemberg).
Reúne el Ladesäulenregister de la Bundesnetzagentur (estático, CC BY 4.0) y los flujos AFIR DATEX II
en tiempo real que los operadores publican en Mobilithek (CC0 / CC BY 4.0 según la fuente).

La API limita las consultas masivas (páginas de 500 o más) por cliente y por minuto. Por eso:
  - las páginas se piden en orden, con pausa, y ante un 429 se espera y se reintenta;
  - el estado es INCREMENTAL: se parte del último estado guardado y solo se piden los puntos
    cuyo estado cambió desde la captura anterior (unas pocas páginas en vez de ~150).
"""
import time
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests

from ..comun import OCPI, UA, corriente, tabla

INFO = dict(pais="DE", nombre="Alemania", fuente="MobiData BW · OCPDB (BNetzA + flujos AFIR de Mobilithek)",
            licencia="CC BY 4.0 (BNetzA) / CC0 o CC BY 4.0 según operador", dinamico=True,
            url="https://mobidata-bw.de/dataset/e-ladesaulen")
INCREMENTAL = True
HOST = "https://api.mobidata-bw.de"
BASE = HOST + "/ocpdb/api/public/v1"
EXCLUIR = {"opendata_swiss"}  # Suiza ya se captura directo de su fuente oficial
PAUSA, ESPERA_429, MAX_429 = 2, 30, 60


def _pedir(url, params=None):
    for i in range(MAX_429 + 4):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=300)
        except requests.RequestException:
            time.sleep(15)
            continue
        if r.status_code == 429:
            if i and i % 10 == 0:
                print(f"  DE: límite de consultas, reintento {i}", flush=True)
            time.sleep(int(r.headers.get("Retry-After") or ESPERA_429))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"MobiData BW no respondió tras varios intentos: {url}")


def _paginas(path, params):
    url, p = BASE + path, params
    while url:
        d = _pedir(url, p)
        yield from d.get("items") or []
        nx = d.get("next_path")
        url, p = (HOST + nx if nx and nx.startswith("/") else nx), None
        if url:
            time.sleep(PAUSA)


def fuentes_tiempo_real():
    d = _pedir(BASE + "/sources", {"limit": 1000})
    return [x["uid"] for x in d["items"] if x.get("realtime_status") == "ACTIVE" and x["uid"] not in EXCLUIR]


def estatico():
    filas = []
    for loc in _paginas("/locations", {"limit": 1000, "country": "DEU"}):
        c = loc.get("coordinates") or {}
        for e in loc.get("evses") or []:
            if e.get("presence") not in (None, "PRESENT"):
                continue
            cs = e.get("connectors") or []
            kws = [x.get("max_electric_power") or 0 for x in cs]
            filas.append(dict(evse_id=e.get("evse_id") or e.get("uid"), sitio_id=loc.get("id"), sitio_nombre=loc.get("name"),
                              operador=(loc.get("operator") or {}).get("name"), lat=c.get("lat"), lon=c.get("lon"),
                              ciudad=loc.get("city"), kw=max(kws) / 1000 if kws and max(kws) else None,
                              corriente=corriente(cs[0].get("power_type")) if cs else None,
                              conectores="|".join(sorted({x.get("standard") or "" for x in cs})),
                              actualizado=e.get("last_updated")))
    return tabla(filas, "DE")


def estados(previo=None, desde=None):
    """previo: Serie evse_id -> código del último estado guardado; desde: hora UTC de esa captura.
    Sin estado previo (o si tiene más de 26 h) se descarga la red completa, lo que tarda varios minutos."""
    params = {"limit": 1000, "source_uids": ",".join(fuentes_tiempo_real())}
    ahora = datetime.now(timezone.utc)
    if previo is not None and len(previo) and desde is not None and ahora - desde < timedelta(hours=26):
        s = previo.copy()
        params["last_updated_since"] = (desde - timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
    else:
        s = pd.Series(dtype="int8")
    modo = "incremental desde " + params["last_updated_since"] if "last_updated_since" in params else "completo"
    print(f"  DE: estado {modo}", flush=True)
    for e in _paginas("/evses", params):
        k = e.get("evse_id") or e.get("uid")
        if e.get("status") in OCPI and e.get("presence") in (None, "PRESENT"):
            s[k] = OCPI[e["status"]]
        elif k in s.index:  # retirado, planificado o ausente
            s = s.drop(k)
    return s
