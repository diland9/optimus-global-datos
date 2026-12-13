"""EE. UU. y Canadá: AFDC (U.S. Department of Energy / NLR). Dominio público. Una fila por estación."""
import os

from ..comun import json_url, tabla

INFO = dict(pais="US", nombre="Estados Unidos y Canadá", fuente="AFDC · Alternative Fuel Stations API (DOE/NLR)",
            licencia="Dominio público (U.S. Government)", dinamico=False,
            url="https://developer.nlr.gov/docs/transportation/alt-fuel-stations-v1/all/")
URL = "https://developer.nlr.gov/api/alt-fuel-stations/v1.json"


def estatico():
    key = os.environ.get("AFDC_API_KEY") or "DEMO_KEY"
    filas = []
    for pais in ("US", "CA"):
        d = json_url(URL, params=dict(api_key=key, fuel_type="ELEC", status="E", access="public", country=pais, limit="all"))
        for s in d["fuel_stations"]:
            l1, l2, dc = (s.get("ev_level1_evse_num") or 0), (s.get("ev_level2_evse_num") or 0), (s.get("ev_dc_fast_num") or 0)
            filas.append(dict(evse_id=f"{pais}-{s['id']}", sitio_id=str(s["id"]), sitio_nombre=s.get("station_name"),
                              operador=s.get("ev_network"), lat=s.get("latitude"), lon=s.get("longitude"),
                              ciudad=f"{s.get('city')}, {s.get('state')}", kw=None,
                              corriente="AC+DC" if dc and (l1 or l2) else ("DC" if dc else "AC"),
                              conectores="|".join(s.get("ev_connector_types") or []), n_puntos=l1 + l2 + dc,
                              precio=s.get("ev_pricing"), actualizado=s.get("updated_at"), pais=pais))
    return tabla(filas, "US")
