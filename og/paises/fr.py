"""Francia: Base nationale consolidée IRVE (transport.data.gouv.fr). Licence Ouverte 2.0 (Etalab)."""
import numpy as np
import pandas as pd

from ..comun import csv_url, tabla

INFO = dict(pais="FR", nombre="Francia", fuente="transport.data.gouv.fr · Base nationale consolidée IRVE",
            licencia="Licence Ouverte 2.0 (Etalab)", dinamico=True,
            url="https://transport.data.gouv.fr/datasets/685965d0ab901919e14a4a1b")
U_EST = "https://transport.data.gouv.fr/resources/84013/download"
U_DIN = "https://transport.data.gouv.fr/resources/84098/download"
PRISES = {"prise_type_2": "T2", "prise_type_combo_ccs": "CCS", "prise_type_chademo": "CHAdeMO",
          "prise_type_ef": "EF", "prise_type_autre": "otra"}


def _si(s):
    return s.astype(str).str.lower().isin(["true", "1", "vrai", "oui"])


def estatico():
    d = csv_url(U_EST)
    kw = pd.to_numeric(d.puissance_nominale, errors="coerce")
    kw = np.where(kw > 2000, kw / 1000, kw)  # algunos operadores informan en W
    con = pd.DataFrame({v: np.where(_si(d[k]), v, "") for k, v in PRISES.items() if k in d})
    conectores = con.apply(lambda r: "|".join(x for x in r if x), axis=1)
    dc = _si(d.get("prise_type_combo_ccs", pd.Series(False, index=d.index))) | _si(d.get("prise_type_chademo", pd.Series(False, index=d.index)))
    return tabla(dict(evse_id=d.id_pdc_itinerance, sitio_id=d.id_station_itinerance, sitio_nombre=d.nom_station,
                      operador=d.nom_operateur.fillna(d.nom_enseigne), lat=d.consolidated_latitude,
                      lon=d.consolidated_longitude, ciudad=d.code_insee_commune.astype("string"), kw=kw,
                      corriente=np.where(dc, "DC", "AC"), conectores=conectores, precio=d.tarification,
                      actualizado=d.date_maj), "FR")


def estados():
    d = csv_url(U_DIN)
    e, o = d.etat_pdc.astype(str), d.occupation_pdc.astype(str)
    cod = np.select([e == "hors_service", (e == "en_service") & (o == "libre"), o.isin(["occupe", "reserve"])],
                    [3, 0, 1], 2)
    return pd.Series(cod, index=d.id_pdc_itinerance.astype(str)).groupby(level=0).last()
