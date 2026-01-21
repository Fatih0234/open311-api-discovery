import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET


WAYBACK_TEMPLATE = "https://web.archive.org/web/{timestamp}id_/{url}"


def wayback_url(url, timestamp):
    if not timestamp:
        return url
    return WAYBACK_TEMPLATE.format(timestamp=timestamp, url=url)


def fetch_bytes(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def parse_xml(data):
    return ET.fromstring(data)


def build_services_url(city):
    path = "services.xml"
    if city["jurisdiction_id"]:
        path += f"?jurisdiction_id={city['jurisdiction_id']}"
    url = urllib.parse.urljoin(city["base_url"], path)
    return wayback_url(url, city["services_timestamp"])


def build_requests_url(city):
    path = "requests.xml"
    if city["jurisdiction_id"]:
        path += f"?jurisdiction_id={city['jurisdiction_id']}"
    url = urllib.parse.urljoin(city["base_url"], path)
    return wayback_url(url, city["requests_timestamp"])


def build_definition_url(city, service_code):
    path = f"services/{service_code}.xml"
    if city["jurisdiction_id"]:
        path += f"?jurisdiction_id={city['jurisdiction_id']}"
    url = urllib.parse.urljoin(city["base_url"], path)
    return wayback_url(url, city["services_timestamp"])


def fetch_services(city):
    url = build_services_url(city)
    data = fetch_bytes(url)
    root = parse_xml(data)
    return {
        service.findtext("service_name"): service.findtext("service_code")
        for service in root.findall("service")
    }


def fetch_first_request_fields(city):
    url = build_requests_url(city)
    data = fetch_bytes(url)
    text = data.decode("utf-8", errors="ignore")
    match = re.search(r"<request\b[^>]*>.*?</request>", text, re.DOTALL)
    if not match:
        return None
    req = ET.fromstring(match.group(0))
    return {
        "service_request_id": req.findtext("service_request_id"),
        "status": req.findtext("status"),
        "requested_datetime": req.findtext("requested_datetime"),
    }


def fetch_definition_attributes(city, service_code):
    url = build_definition_url(city, service_code)
    try:
        data = fetch_bytes(url)
    except Exception as exc:
        return {"error": str(exc), "attributes": []}
    root = parse_xml(data)
    attributes = []
    for attr in root.findall("attribute"):
        attributes.append(
            {
                "code": attr.findtext("code"),
                "datatype": attr.findtext("datatype"),
                "required": attr.findtext("required"),
                "variable": attr.findtext("variable"),
                "datatype_description": attr.findtext("datatype_description"),
            }
        )
    return {"error": None, "attributes": attributes}


CITIES = [
    {
        "name": "Koeln",
        "base_url": "https://sags-uns.stadt-koeln.de/georeport/v2/",
        "jurisdiction_id": "stadt-koeln.de",
        "services_timestamp": None,
        "requests_timestamp": None,
    },
    {
        "name": "Bonn",
        "base_url": "https://anliegen.bonn.de/georeport/v2/",
        "jurisdiction_id": None,
        "services_timestamp": "20221006025815",
        "requests_timestamp": "20221006025815",
    },
    {
        "name": "Rostock",
        "base_url": "https://geo.sv.rostock.de/citysdk/",
        "jurisdiction_id": "rostock.de",
        "services_timestamp": "20210920224439",
        "requests_timestamp": "20211023214810",
    },
]

SERVICE_CONCEPTS = {
    "illegal_dumping": {
        "label": "Illegal dumping / wild trash",
        "services": {
            "Koeln": "Wilder M\u00fcll",
            "Bonn": "Wilde M\u00fcllkippe",
            "Rostock": "M\u00fcllablagerung",
        },
    },
    "traffic_signage": {
        "label": "Traffic signage/marking defects",
        "services": {
            "Koeln": "Defekte Verkehrszeichen",
            "Bonn": "Stra\u00dfenschild defekt",
            "Rostock": "Beschilderung/Markierung schadhaft",
        },
    },
}


def main():
    services_by_city = {}
    for city in CITIES:
        services_by_city[city["name"]] = fetch_services(city)

    core_fields = {}
    for city in CITIES:
        core_fields[city["name"]] = fetch_first_request_fields(city)

    concepts = []
    for concept_key, concept in SERVICE_CONCEPTS.items():
        entries = []
        for city in CITIES:
            city_name = city["name"]
            service_name = concept["services"].get(city_name)
            service_code = services_by_city[city_name].get(service_name)
            definition = fetch_definition_attributes(city, service_code)
            entries.append(
                {
                    "city": city_name,
                    "service_name": service_name,
                    "service_code": service_code,
                    "definition": definition,
                }
            )
        concepts.append({"key": concept_key, "label": concept["label"], "entries": entries})

    output = {"cities": CITIES, "core_fields": core_fields, "concepts": concepts}
    print(json.dumps(output, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
