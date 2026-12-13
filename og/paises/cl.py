"""Chile: cargadorespublicos.cl (Ministerio de Energía y SEC), API pública de la plataforma."""
import pandas as pd

from ..comun import corriente, get, tabla

INFO = dict(pais="CL", nombre="Chile", fuente="cargadorespublicos.cl (Ministerio de Energía y SEC)",
            licencia="Datos públicos, citar Ministerio de Energía y SEC", dinamico=True, url="https://cargadorespublicos.cl/")
URL = "https://cargadorespublicos.cl/api/data"
COD = {"DISPONIBLE": 0, "OCUPADO": 1, "FUERA DE LINEA": 2, "NO DISPONIBLE": 3}
_cache = {}


def _datos():
    if "d" not in _cache:
        _cache["d"] = get(URL, headers=None).json()
    return _cache["d"]


def estatico():
    filas = []
    for loc in _datos():
        c = loc.get("coordinates") or {}
        op = (loc.get("OPC") or {}).get("normalized_name") or (loc.get("owner") or {}).get("name")
        for e in loc.get("evses") or []:
            cs = e.get("connectors") or []
            kws = [x.get("max_electric_power") or 0 for x in cs] + [e.get("max_electric_power") or 0]
            tar = [t for x in cs for t in (x.get("tariffs") or [])]
            filas.append(dict(evse_id=str(e.get("evse_uid")), sitio_id=str(loc.get("location_id")), sitio_nombre=loc.get("name"),
                              operador=op, lat=c.get("latitude"), lon=c.get("longitude"), ciudad=loc.get("commune"),
                              kw=max(kws) or None, corriente=corriente(cs[0].get("power_type")) if cs else None,
                              conectores="|".join(sorted({x.get("standard") or "" for x in cs})),
                              precio=str(tar[0].get("min_price")) if tar else None, actualizado=e.get("last_updated")))
    return tabla(filas, "CL")


def estados():
    _cache.clear()
    return pd.Series({str(e.get("evse_uid")): COD[e["status"]] for loc in _datos() for e in loc.get("evses") or []
                      if e.get("status") in COD})
