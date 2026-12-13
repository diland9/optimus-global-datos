"""Alemania: MobiData BW · OCPDB (Ministerio de Transporte de Baden-Württemberg).
Reúne el Ladesäulenregister de la Bundesnetzagentur (estático, CC BY 4.0) y los flujos AFIR DATEX II
en tiempo real que los operadores publican en Mobilithek (CC0 / CC BY 4.0 según la fuente)."""
import pandas as pd

from ..comun import OCPI, corriente, json_url, tabla

INFO = dict(pais="DE", nombre="Alemania", fuente="MobiData BW · OCPDB (BNetzA + flujos AFIR de Mobilithek)",
            licencia="CC BY 4.0 (BNetzA) / CC0 o CC BY 4.0 según operador", dinamico=True,
            url="https://mobidata-bw.de/dataset/e-ladesaulen")
BASE = "https://api.mobidata-bw.de"
TIEMPO_REAL = ["datex2_chargecloud", "datex2_e_clearing_net", "datex2_ecomovement", "datex2_enbw", "datex2_eulektro",
               "datex2_ewe", "datex2_inergia", "datex2_midorion", "datex2_smatrics", "datex2_taubert", "datex2_tesla",
               "datex2_wirelane", "eaaze_pbw", "ochp_albwerk"]


def _paginas(params):
    path = "/ocpdb/api/public/v1/locations"
    p = {"limit": 5000, "country": "DEU", **params}
    while path:
        d = json_url(BASE + path, params=p)
        yield from d.get("items") or []
        path, p = d.get("next_path"), None


def estatico():
    filas = []
    for loc in _paginas({}):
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


def estados():
    s = {}
    for fuente in TIEMPO_REAL:
        for loc in _paginas({"source_uid": fuente}):
            for e in loc.get("evses") or []:
                if e.get("status") in OCPI and e.get("presence") in (None, "PRESENT"):
                    s[e.get("evse_id") or e.get("uid")] = OCPI[e["status"]]
    return pd.Series(s)
