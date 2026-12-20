#!/usr/bin/env python3
"""Print the UDID of an available iPhone simulator (preferring recent Pro models)."""
import json, subprocess, sys
d = json.loads(subprocess.check_output(["xcrun", "simctl", "list", "devices", "available", "-j"]))
devs = [x for rt, xs in d["devices"].items() if "iOS" in rt for x in xs]
prefs = ["iPhone 17 Pro", "iPhone 17", "iPhone 16 Pro", "iPhone 16"]
pick = next((x for p in prefs for x in devs if x["name"] == p), None) or next(x for x in devs if x["name"].startswith("iPhone"))
print(pick["udid"])
print(pick["name"], file=sys.stderr)
