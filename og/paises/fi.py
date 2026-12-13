"""Finlandia: Fintraffic Digitraffic AFIR (OCPI). Licencia CC BY 4.0, fuente Fintraffic / digitraffic.fi."""
import pandas as pd

from ..comun import OCPI, corriente, json_url, tabla

INFO = dict(pais="FI", nombre="Finlandia", fuente="Fintraffic · Digitraffic AFIR", licencia="CC BY 4.0 (Fintraffic / digitraffic.fi)",
            dinamico=True, url="https://www.digitraffic.fi/en/road-traffic/afir/")
BASE = "https://afir.digitraffic.fi/api/charging-network/v1"


def estatico():
    d = json_url(f"{BASE}/locations?limit=ALL")
    filas = []
    for f in d["features"]:
        p = f["properties"]
        lon, lat = (f.get("geometry") or {}).get("coordinates") or (None, None)
        op = ((p.get("operator") or {}).get("details") or {}).get("name")
        for e in p.get("evses") or []:
            cs = e.get("connectors") or []
            kws = [x.get("maxElectricPower") or 0 for x in cs]
            filas.append(dict(evse_id=e["id"], sitio_id=p.get("id"), sitio_nombre=p.get("name"), operador=op, lat=lat, lon=lon,
                              ciudad=(p.get("address") or {}).get("city"), kw=max(kws) / 1000 if kws and max(kws) else None,
                              corriente=corriente(cs[0].get("powerType")) if cs else None,
                              conectores="|".join(sorted({x.get("standard") or "" for x in cs})),
                              actualizado=e.get("modifiedAt")))
    return tabla(filas, "FI")


def estados():
    d = json_url(f"{BASE}/locations/statuses?limit=ALL")
    return pd.Series({x["evseId"]: OCPI[x["status"]] for x in d["statuses"] if x.get("status") in OCPI})
