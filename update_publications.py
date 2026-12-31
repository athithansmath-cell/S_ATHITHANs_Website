"""Fetch works from the ORCID record named in data.js and write them to auto.js."""
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).parent


def read_orcid(text):
    m = re.search(r'^\s*"?orcid"?:\s*"(\d{4}-\d{4}-\d{4}-\d{3}[\dX])"', text, re.M)
    return m.group(1) if m else None


def parse(record):
    pubs = []
    for group in record.get("group", []):
        s = group["work-summary"][0]
        ids = (s.get("external-ids") or {}).get("external-id", [])
        doi = next((i["external-id-value"] for i in ids if i["external-id-type"] == "doi"), "")
        year = ((s.get("publication-date") or {}).get("year") or {}).get("value")
        pubs.append({
            "year": int(year) if year else "",
            "title": s["title"]["title"]["value"],
            "authors": "",
            "venue": (s.get("journal-title") or {}).get("value", ""),
            "doi": re.sub(r"^https?://(dx\.)?doi\.org/", "", doi),
        })
    return pubs


def main():
    orcid = read_orcid((ROOT / "data.js").read_text(encoding="utf-8"))
    if not orcid:
        print("No ORCID iD in data.js yet, nothing to do.")
        return
    req = urllib.request.Request(f"https://pub.orcid.org/v3.0/{orcid}/works",
                                 headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        pubs = parse(json.load(r))
    if not pubs:
        sys.exit("ORCID returned no works; auto.js left unchanged.")
    (ROOT / "auto.js").write_text("window.AUTO = " + json.dumps(pubs, indent=1) + ";\n", encoding="utf-8")
    print(f"Wrote {len(pubs)} works.")


if __name__ == "__main__":
    main()
