#!/usr/bin/env python3
import argparse
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parents[1]
errors = []


def fail(message):
    errors.append(message)


def validate_registry(registry):
    if not isinstance(registry.get("plugins"), list) or not registry["plugins"]:
        fail("registry.json must contain a non-empty plugins array")
        return
    seen = set()
    for index, plugin in enumerate(registry["plugins"]):
        label = plugin.get("id") or f"plugins[{index}]"
        for field in ("id", "name", "version", "url", "sinceBuild", "description"):
            if not plugin.get(field):
                fail(f"{label}: missing {field}")
        if plugin.get("id") in seen:
            fail(f"{label}: duplicate plugin id")
        seen.add(plugin.get("id"))
        if plugin.get("url") and not plugin["url"].startswith("https://"):
            fail(f"{label}: download URL must use HTTPS")
        if plugin.get("version") and not re.match(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$", plugin["version"]):
            fail(f"{label}: version should be semantic-version-like")
        if plugin.get("sinceBuild") and not re.match(r"^\d+(?:\.\d+)?$", plugin["sinceBuild"]):
            fail(f"{label}: sinceBuild should look like 262 or 262.0")


def validate_xml(path):
    try:
        tree = ET.parse(path)
    except Exception as exc:
        fail(f"site/updatePlugins.xml: invalid XML: {exc}")
        return
    root_element = tree.getroot()
    if root_element.tag != "plugins":
        fail("site/updatePlugins.xml: root element must be <plugins>")
    plugins = root_element.findall("plugin")
    if not plugins:
        fail("site/updatePlugins.xml: must contain at least one <plugin>")
    ids = set()
    for plugin in plugins:
        plugin_id = plugin.get("id")
        if plugin_id in ids:
            fail(f"site/updatePlugins.xml: duplicate plugin id {plugin_id}")
        ids.add(plugin_id)
        for attr in ("id", "url", "version"):
            if not plugin.get(attr):
                fail(f"site/updatePlugins.xml: plugin {plugin_id or '<unknown>'} missing @{attr}")
        if plugin.find("idea-version") is None:
            fail(f"site/updatePlugins.xml: plugin {plugin_id or '<unknown>'} missing <idea-version>")


def check_urls(registry):
    for plugin in registry.get("plugins", []):
        url = plugin.get("url")
        if not url:
            continue
        request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "registry-validator"})
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                if response.status >= 400:
                    fail(f"{plugin.get('id')}: download URL returned HTTP {response.status}")
        except Exception as exc:
            fail(f"{plugin.get('id')}: download URL check failed: {exc}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-urls", action="store_true")
    args = parser.parse_args()

    try:
        registry = json.loads((root / "registry.json").read_text())
    except Exception as exc:
        print(f"error: registry.json: invalid JSON: {exc}", file=sys.stderr)
        return 1

    validate_registry(registry)
    validate_xml(root / "site" / "updatePlugins.xml")
    if args.check_urls:
        check_urls(registry)

    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"validated registry with {len(registry['plugins'])} plugin(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
