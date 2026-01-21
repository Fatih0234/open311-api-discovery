# Open311 German City Analysis

## Sources and endpoints
- Source list: https://wiki.open311.org/GeoReport_v2/Servers/
- Production services URLs (as listed in the source):
  - Köln / Cologne: https://sags-uns.stadt-koeln.de/georeport/v2/services.xml?jurisdiction_id=stadt-koeln.de
  - Bonn: http://anliegen.bonn.de/georeport/v2/services.xml?jurisdiction_id=ville.quebec.qc.ca
  - Rostock: https://geo.sv.rostock.de/citysdk/services.xml?jurisdiction_id=rostock.de

Note: Bonn and Rostock production endpoints did not respond during extraction on 2026-01-21, so Wayback snapshots were used for `services.xml` and `requests.xml`. Köln was queried live.

## Common issue types selected
- Illegal dumping / wild trash
  - Köln: Wilder Müll (service_code 1.1)
  - Bonn: Wilde Müllkippe (service_code 1.5)
  - Rostock: Müllablagerung (service_code 99)
- Traffic signage/marking defects
  - Köln: Defekte Verkehrszeichen (service_code 2.4.2)
  - Bonn: Straßenschild defekt (service_code 3.4)
  - Rostock: Beschilderung/Markierung schadhaft (service_code 96)

## Comparison table

| City | Service Name | Required Custom Attributes |
| --- | --- | --- |
| Köln | Wilder Müll | None exposed (service definition endpoint returned 404; metadata=false) |
| Bonn | Wilde Müllkippe | None exposed (service definition endpoint returned 404; metadata=false) |
| Rostock | Müllablagerung | None exposed (service definition endpoint returned 404; metadata=false) |
| Köln | Defekte Verkehrszeichen | None exposed (service definition endpoint returned 404; metadata=false) |
| Bonn | Straßenschild defekt | None exposed (service definition endpoint returned 404; metadata=false) |
| Rostock | Beschilderung/Markierung schadhaft | None exposed (service definition endpoint returned 404; metadata=false) |

## Core fields check
- Köln `requests.xml`: `service_request_id`, `status`, `requested_datetime` present (sample: 29347-2025, closed, 2025-10-24T06:02:24+02:00).
- Bonn `requests.xml` (Wayback): `service_request_id`, `status`, `requested_datetime` present (sample: 1255-2022, closed, 2022-02-07T11:49:17+01:00).
- Rostock `requests.xml` (Wayback): `service_request_id`, `status`, `requested_datetime` present (sample: 70103, open, 2021-10-23T20:51:39+02:00).

## Schema friction assessment
- Core request fields are consistent across the evaluated cities, enabling a shared base schema for service requests.
- No custom attributes were exposed for the selected services, indicating minimal schema extension in these implementations.
- The largest heterogeneity is in service taxonomy and naming; a normalization layer is required to map service_code values to shared categories.
- Endpoint availability varies (Bonn and Rostock were offline), so ingestion should include health checks and fallback strategies (e.g., cached snapshots) for resilience.
