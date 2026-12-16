"""Resolve scientific names to NCBI taxids, for new producer rows.

Every new producer in producer.csv needs an ncbi_taxid before build_tree.py can
place it on a backbone. This script does that lookup for a list of names and
reports, for each one, whether it resolved, was ambiguous, or is simply not in
NCBI taxonomy -- and whether the catalog already holds it.

    python3 scripts/lookup_taxids.py "Atrax robustus" "Hadronyche versuta"
    python3 scripts/lookup_taxids.py --file names.txt

Names resolved here are confirmed against NCBI's own record, so a taxid that
belongs to a different organism than the one you meant shows up as a name
mismatch rather than silently entering the catalog.
"""
import argparse
import csv
import json
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

# --- Public-API etiquette -----------------------------------------------------
# NCBI allows 3 requests/second without an API key and answers an HTML error page
# rather than JSON when you exceed it. Pace every call and identify ourselves.
USER_AGENT = "toxonomy-catalog-builder (https://github.com/jeargle/toxonomy)"
MIN_INTERVAL = 0.4
SESSION = requests.Session()
SESSION.headers["User-Agent"] = USER_AGENT


def esearch(name, timeout=30):
    """Taxids matching one scientific name.

    Returns (idlist, error). error is set when NCBI answered with something
    other than the expected JSON, which means a throttle or an outage -- not
    an absent taxon.
    """
    try:
        resp = SESSION.get(EUTILS + "esearch.fcgi", timeout=timeout,
                           params={"db": "taxonomy", "term": name, "retmode": "json"})
    except requests.RequestException as exc:
        return [], f"request failed: {exc}"
    if resp.status_code != 200:
        return [], f"HTTP {resp.status_code}"
    try:
        return json.loads(resp.text)["esearchresult"]["idlist"], None
    except (ValueError, KeyError):
        return [], "not JSON (throttled or an outage): " + " ".join(resp.text.split())[:120]


def efetch_names(taxids, timeout=60):
    """{taxid: (scientific_name, rank)} for taxids, in one request."""
    if not taxids:
        return {}
    import xml.etree.ElementTree as ET
    resp = SESSION.get(EUTILS + "efetch.fcgi", timeout=timeout,
                       params={"db": "taxonomy", "id": ",".join(taxids), "retmode": "xml"})
    resp.raise_for_status()
    return {node.findtext("TaxId"): (node.findtext("ScientificName"), node.findtext("Rank"))
            for node in ET.fromstring(resp.text).findall("Taxon")}


def catalog_taxids():
    """{ncbi_taxid: scientific_name} already recorded in taxon.csv."""
    path = ROOT / "data" / "taxon.csv"
    if not path.exists():
        return {}
    with path.open(newline="") as fh:
        return {r["ncbi_taxid"]: r["scientific_name"] for r in csv.DictReader(fh)}


def classify(name, idlist, error, known, fetched):
    """One row of the report: (status, taxid, detail)."""
    if error:
        return "ERROR", "", error
    if not idlist:
        return "none", "", "no NCBI taxonomy node matches this name"
    if len(idlist) > 1:
        return "ambiguous", ",".join(idlist), f"{len(idlist)} matches; pick one by hand"
    taxid = idlist[0]
    found, rank = fetched.get(taxid, (None, None))
    detail = f"{found} ({rank})" if found else "name not confirmed"
    if found and found.lower() != name.lower():
        return "MISMATCH", taxid, f"you asked for {name!r}, NCBI says {found!r} ({rank})"
    if taxid in known:
        return "in catalog", taxid, detail + "; already in taxon.csv"
    return "ok", taxid, detail


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="scientific names, quoted")
    ap.add_argument("--file", type=Path, help="file with one name per line")
    ap.add_argument("--sleep", type=float, default=MIN_INTERVAL,
                    help=f"seconds between requests (default {MIN_INTERVAL}; "
                         "NCBI allows 3/s without an API key)")
    args = ap.parse_args(argv)

    names = list(args.names)
    if args.file:
        names += [ln.strip() for ln in args.file.read_text().splitlines() if ln.strip()]
    if not names:
        ap.error("give at least one name, or --file")

    results = []
    for i, name in enumerate(names):
        if i:
            time.sleep(args.sleep)
        results.append((name, *esearch(name)))

    found = [idlist[0] for _, idlist, err in results if not err and len(idlist) == 1]
    time.sleep(args.sleep)
    try:
        fetched = efetch_names(found)
    except (requests.RequestException, ValueError) as exc:
        print(f"note: could not confirm names against NCBI ({exc})", file=sys.stderr)
        fetched = {}

    known = catalog_taxids()
    width = max(len(n) for n in names)
    problems = 0
    for name, idlist, error in results:
        status, taxid, detail = classify(name, idlist, error, known, fetched)
        if status in ("ERROR", "MISMATCH", "ambiguous", "none"):
            problems += 1
        print(f"{name:<{width}}  {taxid:<10} {status:<10} {detail}")
    if problems:
        print(f"\n{problems} name(s) need attention. An ERROR is a throttle or an outage, "
              "not an absent taxon: rerun those with a longer --sleep.", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
