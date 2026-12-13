# Catálogo mundial de fuentes de datos de carga pública

Revisión del 13 de diciembre de 2026. Todas las fuentes se probaron en vivo desde un script.

**Cómo leer la tabla:**
- **Conectada:** la captura automática ya la descarga.
- **Abierta:** se puede descargar sin clave, pero todavía no está conectada.
- **Clave gratuita:** pide registrarse para obtener una clave. Las claves no se crean desde este proyecto: las tiene que sacar el dueño de la cuenta.
- **Convenio:** el acceso se pide por correo o requiere una cuenta aprobada.
- **Sin API:** no hay datos abiertos por país.

## 1. Conectadas

| País | Fuente | URL | Formato | Inventario | Estado en vivo | Licencia |
|---|---|---|---|---|---|---|
| 🇫🇷 Francia | Base nationale consolidée IRVE | transport.data.gouv.fr/resources/84013 (estático) y 84098 (dinámico) | CSV | ~182 mil puntos, diario | ~125 mil puntos, casi en tiempo real | Licence Ouverte 2.0 |
| 🇳🇱 Países Bajos | NDW (NAP) | opendata.ndw.nu/charging_point_locations_ocpi.json.gz | OCPI 2.2 | ~220 mil puntos | sí, al minuto | NDW open data |
| 🇩🇪 Alemania | MobiData BW · OCPDB (Ladesäulenregister de la BNetzA + 14 flujos AFIR de Mobilithek) | api.mobidata-bw.de/ocpdb/api/public/v1/locations?country=DEU | OCPI (JSON paginado, `next_path`) | ~279 mil puntos en ~100 mil sitios | ~145 mil puntos de 14 fuentes (Tesla, EnBW, Eco-Movement, e-clearing.net, Chargecloud, Wirelane, EWE…) | CC BY 4.0 (BNetzA) y CC0 / CC BY según operador |
| 🇨🇭 Suiza | BFE · ich-tanke-strom.ch | data.geo.admin.ch/ch.bfe.ladestellen-elektromobilitaet/{data,status}/oicp/… | OICP JSON (gzip) | ~20 mil puntos | sí | opendata.swiss, con cita |
| 🇫🇮 Finlandia | Fintraffic Digitraffic AFIR | afir.digitraffic.fi/api/charging-network/v1/locations?limit=ALL y …/locations/statuses?limit=ALL | GeoJSON OCPI; también DATEX II 3.7 | ~27 mil puntos | sí | CC BY 4.0 |
| 🇨🇱 Chile | cargadorespublicos.cl (Ministerio de Energía y SEC) | cargadorespublicos.cl/api/data | JSON tipo OCPI | ~1.700 cargadores | sí | datos públicos |
| 🇺🇸 EE. UU. · 🇨🇦 Canadá | AFDC (DOE / NLR) | developer.nlr.gov/api/alt-fuel-stations/v1.json | JSON | ~99 mil estaciones, ~309 mil puertos | no (solo hay estado en las estaciones NEVI, vía la API de cada operador) | dominio público |

Para EE. UU. funciona la clave pública `DEMO_KEY` (50 consultas al día; la captura usa 2). Con una clave gratuita propia (secreto `AFDC_API_KEY` del repositorio) el límite sube: se pide en developer.nlr.gov/signup.

## 2. Abiertas, no conectadas todavía

| País | Fuente | URL | Qué entrega | Por qué no está conectada |
|---|---|---|---|---|
| 🇩🇪 Alemania | Ladesäulenregister de la BNetzA, archivo completo | data.bundesnetzagentur.de/…/Ladesaeulenregister_BNetzA_AAAA-MM-DD.csv (el nombre cambia con cada versión; se enlaza desde la página DownloadundKontakt) | ~50 MB, estático, CC BY 4.0 | Ya viene incluido en OCPDB. La API ArcGIS oficial pide token |
| 🇧🇪 Bélgica | Road (operador) en el NAP belga | roaming.road.io/files/9ef09c78-…/locations.json | OCPI de un solo operador | Cubre poco. Los demás feeds del NAP (Eco-Movement, Tesla, Monta, Gireve) piden clave o convenio |
| 🇬🇧 Reino Unido | char.gy | API OCPI pública (locations y tariffs) | un operador | La ley obliga a cada operador a publicar OCPI, pero no hay agregador abierto (el DfT contrató a Zapmap solo para estadística) |
| 🇵🇹 Portugal | Capa ArcGIS municipal "Postos de Carregamento Mobi E" | services.arcgis.com/1dSrzEWVQn5kHHyK/…/POITransportes/FeatureServer/2 | 157 puntos, local | Es un municipio, no la red nacional MOBI.E (sin API pública) |
| 🇮🇪 Irlanda | CSO (estadísticas) y Smart Dublin | ws.cso.ie … PCIEV01-03; data.smartdublin.ie | cantidades por zona; puntos de un condado | Solo agregados o datos locales; el NAP AFIR de TII todavía no publica |
| 🌍 Global | OpenStreetMap (Overpass, `amenity=charging_station`) | overpass-api.de/api/interpreter | ubicaciones comunitarias, sin estado | Útil como respaldo para Latinoamérica; el servidor público estaba saturado al probar (502) |

## 3. Clave gratuita (registro del dueño de la cuenta)

| País | Fuente | Dónde registrarse | Qué entrega |
|---|---|---|---|
| 🇪🇸 España | REVE (Red Eléctrica), API externa v1 | mapareve.es/docs/api/external/v1 | estado operativo y tarifas OCPI. **Ya está capturada en Optimus España**; solo uso no comercial, citando a REE |
| 🇳🇴 Noruega | NOBIL (Enova) | info.nobil.no → API key | inventario muy completo; "NOBIL Real-time" con estado de los grandes operadores |
| 🇦🇹 Austria | E-Control Ladestellenverzeichnis | e-control.at → API Ladestellenverzeichnis | registro nacional con precios (obligatorios en Austria) |
| 🇸🇪 Suecia | Trafikverket API | api.trafikinfo.trafikverket.se (registro y clave; consultas por POST) | datos AFIR del NAP sueco |
| 🇵🇱 Polonia | EIPA (UDT) | eipa.udt.gov.pl/reader/docs | `pool` (estaciones) y `dynamic` (precios y estado) |
| 🇰🇷 Corea del Sur | data.go.kr · Korea Environment Corporation | data.go.kr (clave de servicio; sin clave responde `SERVICE_KEY_IS_NULL`) | cargadores y estado de operación, red muy grande |
| 🌍 Global | Open Charge Map | openchargemap.org → My Profile → API keys | base comunitaria mundial, sin estado |

## 4. Convenio, cuenta aprobada o bloqueadas

| País | Situación |
|---|---|
| 🇩🇰 Dinamarca | NAP "Dataudveksler" (Vejdirektoratet): pide login |
| 🇱🇹 Lituania | Via Lietuva publica DATEX II estático (ev.vialietuva.lt/publicdata/…), pero el sitio bloquea los accesos automáticos con Cloudflare. No se fuerza |
| 🇧🇪 Bélgica | Eco-Movement NAP (nap-be.eco-movement.com) y la API OCPI de Tesla responden 401: requieren credenciales |
| 🇬🇧 Reino Unido | Gridserve, Shell Recharge, Ionity, Blink, GeniePoint, MFG, bp pulse, Go Zero: piden la clave por formulario o correo |
| 🇮🇹 Italia | La PUN (piattaformaunicanazionale.it, ~66 mil puntos con estado) es un mapa público sin API documentada ni descarga. Se puede pedir el acceso a GSE o MASE |
| 🇳🇿 Nueva Zelanda | El catálogo de datos (catalogue.data.govt.nz) bloquea las consultas automáticas |
| 🇦🇺 Australia | data.gov.au no respondió en la prueba; no hay registro nacional abierto conocido |
| 🇹🇼 Taiwán | data.gov.tw rechazó la consulta (405); falta encontrar un conjunto específico |

## 5. Sin datos abiertos por país

🇺🇾 Uruguay (UTE tiene un mapa de unas 212 estaciones; la vía es un convenio), 🇧🇷 Brasil, 🇲🇽 México, 🇨🇴 Colombia, 🇵🇪 Perú, 🇦🇷 Argentina, 🇨🇷 Costa Rica, 🇧🇴 Bolivia, 🇯🇵 Japón, 🇨🇳 China, 🇮🇳 India: no se encontró un registro oficial con API. Las alternativas son OpenStreetMap, Open Charge Map, convenios con reguladores u operadores, o proveedores comerciales.

## Qué viene

- **Punto de acceso europeo común** (AFIR, plazo 31-dic-2026): si se publica abierto, podría reemplazar a varios NAP con una sola integración.
- **Reino Unido:** agregar uno por uno los feeds OCPI que entregan clave, o un convenio con Zapmap.
- **Claves gratuitas:** cuando estén como secretos del repositorio, se conectan Noruega, Austria, Polonia, Suecia y Corea.
