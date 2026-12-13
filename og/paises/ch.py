"""Suiza: Oficina Federal de Energía (BFE), ich-tanke-strom.ch, formato OICP. Datos abiertos con cita de la fuente."""
import pandas as pd

from ..comun import json_url, tabla

INFO = dict(pais="CH", nombre="Suiza", fuente="BFE · ich-tanke-strom.ch (OICP)", licencia="opendata.swiss, con cita de la fuente",
            dinamico=True, url="https://opendata.swiss/en/dataset/ladestationen-fuer-elektroautos")
BASE = "https://data.geo.admin.ch/ch.bfe.ladestellen-elektromobilitaet"
COD = {"Available": 0, "Occupied": 1, "Reserved": 1, "Unknown": 2, "OutOfService": 3}


def estatico():
    d = json_url(f"{BASE}/data/oicp/ch.bfe.ladestellen-elektromobilitaet.json")
    filas = []
    for op in d["EVSEData"]:
        for r in op["EVSEDataRecord"]:
            g = ((r.get("GeoCoordinates") or {}).get("Google") or "").split()
            fac = r.get("ChargingFacilities") or []
            kws = [float(f["power"]) for f in fac if str(f.get("power") or "").replace(".", "", 1).isdigit()]
            pt = " ".join(str(f.get("powertype") or "") for f in fac).upper()
            nom = r.get("ChargingStationNames") or []
            nom = [nom] if isinstance(nom, dict) else nom
            filas.append(dict(evse_id=r["EvseID"], sitio_id=r.get("ChargingPoolID") or r.get("ChargingStationId"),
                              sitio_nombre=nom[0]["value"] if nom else None, operador=op.get("OperatorName"),
                              lat=g[0] if len(g) == 2 else None, lon=g[1] if len(g) == 2 else None,
                              ciudad=(r.get("Address") or {}).get("City"), kw=max(kws) if kws else None,
                              corriente="DC" if "DC" in pt else ("AC" if "AC" in pt else None),
                              conectores="|".join(r.get("Plugs") or []), precio=None, actualizado=r.get("lastUpdate")))
    return tabla(filas, "CH")


def estados():
    d = json_url(f"{BASE}/status/oicp/ch.bfe.ladestellen-elektromobilitaet.json")
    s = {x["EvseID"]: COD[x["EVSEStatus"]] for op in d["EVSEStatuses"] for x in op["EVSEStatusRecord"]
         if x.get("EVSEStatus") in COD}
    return pd.Series(s)
