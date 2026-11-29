#!/usr/bin/env python3
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry.json"
OUTPUT = ROOT / "site" / "updatePlugins.xml"


def build_tree(registry):
    root = ET.Element("plugins")
    for entry in registry["plugins"]:
        attrs = {
            "id": entry["id"],
            "url": entry["url"],
            "version": entry["version"],
        }
        plugin = ET.SubElement(root, "plugin", attrs)
        idea_attrs = {"since-build": entry["sinceBuild"]}
        if entry.get("untilBuild"):
            idea_attrs["until-build"] = entry["untilBuild"]
        ET.SubElement(plugin, "idea-version", idea_attrs)
        ET.SubElement(plugin, "name").text = entry["name"]
        ET.SubElement(plugin, "description").text = entry["description"]
    return root


def render(registry):
    root = build_tree(registry)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"


def main():
    registry = json.loads(REGISTRY.read_text())
    xml = render(registry)
    if "--check" in sys.argv:
        if not OUTPUT.exists() or OUTPUT.read_text() != xml:
            print(f"error: {OUTPUT.relative_to(ROOT)} is stale; run scripts/generate.py", file=sys.stderr)
            return 1
        print(f"{OUTPUT.relative_to(ROOT)} is up to date")
        return 0
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(xml)
    print(f"wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
