#!/usr/bin/env python3
"""Prepend a Dayline release to store.json and keep every source format in sync.

The source must read the same in FlareStore, SideStore, AltStore, ESign, Feather and
Scarlet. AltStore 2.x clients read `apps[].versions[]`; ESign-style clients (and
FlareStore's ESign mode) only read the legacy app-level fields `version`,
`versionDate`, `versionDescription`, `downloadURL` and `size`. This script writes both,
so a release can never update one family of clients and not the other.

usage: tools/add_release.py VERSION BUILD IPA_PATH NOTES_FILE
       (downloadURL = GitHub release v<VERSION> asset named like the IPA file)
"""
import datetime, hashlib, json, os, sys

REPO = "nirobhaq/dayline-store"
HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(HERE, "..", "store.json")


def mirror_legacy_fields(app: dict) -> None:
    """Copy the newest `versions[0]` into the legacy single-version fields."""
    latest = app["versions"][0]
    app["version"] = latest["version"]
    app["versionDate"] = latest["date"]
    app["versionDescription"] = latest["localizedDescription"]
    app["downloadURL"] = latest["downloadURL"]
    app["size"] = latest["size"]


def main() -> None:
    if len(sys.argv) == 2 and sys.argv[1] == "--sync-only":
        data = json.load(open(STORE))
        mirror_legacy_fields(data["apps"][0])
        write(data)
        return
    version, build, ipa, notes_file = sys.argv[1:5]
    notes = open(notes_file).read().strip()
    blob = open(ipa, "rb").read()
    data = json.load(open(STORE))
    app = data["apps"][0]
    if app["versions"][0]["version"] == version:
        sys.exit(f"store.json already lists {version}")
    app["versions"].insert(0, {
        "version": version,
        "buildVersion": build,
        "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "localizedDescription": notes,
        "downloadURL": f"https://github.com/{REPO}/releases/download/v{version}/{os.path.basename(ipa)}",
        "size": len(blob),
        "sha256": hashlib.sha256(blob).hexdigest(),
        "minOSVersion": "26.0",
    })
    mirror_legacy_fields(app)
    write(data)
    print(f"added {version} ({build}), {len(blob)} bytes")


def write(data: dict) -> None:
    with open(STORE, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
