import csv
import io
import json
import re
from xml.etree import ElementTree as ET

from services.errors import ServiceError


_XML_NIL = "{http://www.w3.org/2001/XMLSchema-instance}nil"
_INVALID_XML_TEXT = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")
_YAML_ESCAPE = re.compile(r"[\x7f-\x9f\u2028\u2029\ufeff\ufffe\uffff]")


def _flatten(record: dict, prefix: str = "") -> dict:
    flat = {}
    for key, value in record.items():
        column = f"{prefix}{key}"
        if isinstance(value, dict):
            flat.update(_flatten(value, f"{column}_"))
        else:
            flat[column] = json.dumps(value) if isinstance(value, bool) else value
    return flat


def _csv_text(records: list[dict], columns: list[str]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns)
    writer.writeheader()
    writer.writerows(_flatten(record) for record in records)
    return stream.getvalue()


def _append_xml(element: ET.Element, value) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            _append_xml(ET.SubElement(element, key), child)
    elif isinstance(value, list):
        for child in value:
            _append_xml(ET.SubElement(element, "item"), child)
    elif value is None:
        element.set(_XML_NIL, "true")
    else:
        element.text = value if isinstance(value, str) else json.dumps(value)
        if _INVALID_XML_TEXT.search(element.text):
            raise ServiceError("В инвентаре есть символы, недопустимые в XML 1.0")


def _xml_text(records: list[dict], root_tag: str) -> str:
    root = ET.Element(root_tag)
    _append_xml(root, records)
    ET.indent(root)
    return ET.tostring(root, encoding="unicode", xml_declaration=True).replace("\r", "&#13;") + "\n"


def _yaml_scalar(value) -> str:
    # Кавычки сохраняют строковый тип значений вроде "null" и дат.
    text = json.dumps(value, ensure_ascii=False, allow_nan=False)
    return _YAML_ESCAPE.sub(lambda match: f"\\u{ord(match[0]):04x}", text)


def _yaml_lines(value, indent: int = 0):
    padding = " " * indent
    if isinstance(value, dict) and value:
        entries = ((_yaml_scalar(key) + ":", child) for key, child in value.items())
    elif isinstance(value, list) and value:
        entries = (("-", child) for child in value)
    else:
        yield padding + _yaml_scalar(value)
        return

    for marker, child in entries:
        if isinstance(child, (dict, list)) and child:
            yield padding + marker
            yield from _yaml_lines(child, indent + 2)
        else:
            yield f"{padding}{marker} {_yaml_scalar(child)}"


def serialize_records(
    records: list[dict], field_template: dict, xml_root: str
) -> dict[str, str]:
    """Serialize one dataset, keeping CSV headers even when it is empty."""
    return {
        "data.json": json.dumps(records, ensure_ascii=False, indent=2) + "\n",
        "data.csv": _csv_text(records, list(_flatten(field_template))),
        "data.xml": _xml_text(records, xml_root),
        "data.yaml": "\n".join(_yaml_lines(records)) + "\n",
    }
