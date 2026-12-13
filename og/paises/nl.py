"""Países Bajos: NDW (Punto de Acceso Nacional), ubicaciones OCPI 2.2 con estado. Condiciones de uso NDW (datos abiertos)."""
import pandas as pd

from ..comun import OCPI, corriente, json_url, tabla

INFO = dict(pais="NL", nombre="Países Bajos", fuente="NDW · charging_point_locations_ocpi (OCPI 2.2)",
            licencia="NDW open data (docs.ndw.nu/algemeen/data-gebruiksvoorwaarden)", dinamico=True,
            url="https://opendata.ndw.nu/")
URL = "https://opendata.ndw.nu/charging_point_locations_ocpi.json.gz"
_cache = {}


def _datos():
    if "d" not in _cache:
        _cache["d"] = json_url(URL)
    return _cache["d"]


def estatico():
    filas = []
    for loc in _datos():
        c = loc.get("coordinates") or {}
        op = (loc.get("operator") or {}).get("name") or (loc.get("owner") or {}).get("name")
        for e in loc.get("evses") or []:
            if e.get("status") == "REMOVED":
                continue
            cs = e.get("connectors") or []
            kws = [x.get("max_electric_power") or 0 for x in cs]
            filas.append(dict(evse_id=e.get("evse_id") or e.get("uid"), sitio_id=loc.get("id"), sitio_nombre=loc.get("name"),
                              operador=op, lat=c.get("latitude"), lon=c.get("longitude"), ciudad=loc.get("city"),
                              kw=max(kws) / 1000 if kws and max(kws) else None,
                              corriente=corriente(cs[0].get("power_type")) if cs else None,
                              conectores="|".join(sorted({x.get("standard") or "" for x in cs})),
                              actualizado=e.get("last_updated")))
    return tabla(filas, "NL")


def estados():
    _cache.clear()
    s = {}
    for loc in _datos():
        for e in loc.get("evses") or []:
            if e.get("status") in OCPI:
                s[e.get("evse_id") or e.get("uid")] = OCPI[e["status"]]
    return pd.Series(s)
