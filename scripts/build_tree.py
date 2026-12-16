"""Rebuild the species-tree backbone from producer.csv.

Eukaryotes: Open Tree of Life induced subtree (a real phylogeny).
Bacteria/Archaea: NCBI taxonomy cladogram, a PLACEHOLDER until a GTDB-based tree
replaces it. GTDB lineages are filled separately by scripts/fill_gtdb.py from
GTDB's release files; this script carries forward whatever taxon.csv already holds.

The two domains are written as SEPARATE trees on purpose. Joining them would
require asserting a root relationship these sources do not support.
"""
import csv
import io
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from Bio import Phylo

ROOT = Path(__file__).resolve().parent.parent
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
OTL = "https://api.opentreeoflife.org/v3/"
DOMAINS = ("Bacteria", "Archaea", "Eukaryota")

# --- Public-API etiquette -----------------------------------------------------
# NCBI and Open Tree are free, shared services: identify ourselves, batch what the
# API allows, and keep this script out of CI.
USER_AGENT = "toxonomy-catalog-builder (https://github.com/jeargle/toxonomy)"
SESSION = requests.Session()
SESSION.headers["User-Agent"] = USER_AGENT


def fetch_ncbi(taxids):
    """NCBI taxonomy records for a list of taxids."""
    resp = SESSION.get(EUTILS + "efetch.fcgi", timeout=90,
                        params={"db": "taxonomy", "id": ",".join(map(str, taxids)),
                                "retmode": "xml"})
    resp.raise_for_status()
    out = {}
    for node in ET.fromstring(resp.text).findall("Taxon"):
        name = node.findtext("ScientificName")
        ex = node.find("LineageEx")
        lineage = [t.findtext("ScientificName") for t in ex.findall("Taxon")] if ex is not None else []
        out[name] = {
            "taxid": int(node.findtext("TaxId")), "rank": node.findtext("Rank"),
            "lineage_str": node.findtext("Lineage"), "lineage": lineage,
            "domain": next((d for d in lineage if d in DOMAINS),
                           name if name in DOMAINS else None)}
    return out


def match_ott(names):
    """Open Tree TNRS match; returns {name: ott_id}."""
    resp = SESSION.post(OTL + "tnrs/match_names", json={"names": names}, timeout=60)
    resp.raise_for_status()
    out = {}
    for res in resp.json()["results"]:
        if res["matches"]:
            out[res["name"]] = res["matches"][0]["taxon"]["ott_id"]
    return out


def induced_subtree(ott_ids):
    """Open Tree induced subtree; returns (newick, broken_ott_ids, pruned_ott_ids).

    Ids absent from the synthetic tree make the whole call fail with HTTP 400,
    so they are dropped and the call retried once. "broken" ids are in the tree
    but not as a node of their own; "pruned" ids are not in it at all.
    """
    ids = list(ott_ids)
    pruned = set()
    for _ in range(2):
        resp = SESSION.post(OTL + "tree_of_life/induced_subtree", timeout=90,
                             json={"ott_ids": ids, "label_format": "name_and_id"})
        if resp.status_code == 200:
            body = resp.json()
            broken = {int(k.replace("ott", "")) for k in body.get("broken", {})}
            return body["newick"], broken, pruned
        unknown = resp.json().get("unknown", {})
        if not unknown:
            resp.raise_for_status()
        pruned |= {int(k.replace("ott", "")) for k in unknown}
        ids = [i for i in ids if i not in pruned]
    resp.raise_for_status()


def relabel(newick, ott_to_name):
    """Replace Open Tree tip labels with catalog taxon names; drop internal labels."""
    tree = Phylo.read(io.StringIO(newick), "newick")
    for clade in tree.get_terminals():
        found = re.search(r"ott(\d+)$", (clade.name or "").replace(" ", "_"))
        if found:
            clade.name = ott_to_name.get(int(found.group(1)), clade.name)
    for clade in tree.get_nonterminals():
        clade.name = None
    tree.ladderize()
    buf = io.StringIO()
    Phylo.write(tree, buf, "newick")
    return buf.getvalue().strip()


def cladogram(paths, catalog):
    """Newick cladogram from lineage paths; catalog taxa keep labels when internal."""
    trie = {}
    for path in paths.values():
        node = trie
        for step in path:
            node = node.setdefault(step, {})

    def render(node, label):
        tag = f"'{label}'" if label in catalog else ""
        if not node:
            return tag or f"'{label}'"
        kids = ",".join(render(v, k) for k, v in sorted(node.items()))
        return f"({kids}){tag}" if (len(node) > 1 or tag) else kids

    roots = [render(v, k) for k, v in sorted(trie.items())]
    return ("(" + ",".join(roots) + ");") if len(roots) > 1 else roots[0] + ";"


def cached_gtdb(path):
    """{scientific_name: gtdb_lineage} already stored in taxon.csv."""
    if not path.exists():
        return {}
    with path.open(newline="") as handle:
        return {r["scientific_name"]: r["gtdb_lineage"]
                for r in csv.DictReader(handle) if r["gtdb_lineage"]}


def main():
    data = ROOT / "data"
    producers = list(csv.DictReader((data / "producer.csv").open()))
    names = sorted({r["taxon_name"] for r in producers})
    ncbi = fetch_ncbi(sorted({int(r["ncbi_taxid"]) for r in producers}))
    ott = match_ott(names)

    # One call over ALL taxa to learn which are broken on the Open Tree backbone,
    # then a eukaryote-only call for the tree itself (bacteria go to the cladogram).
    _, broken, pruned = induced_subtree([ott[n] for n in names if n in ott])
    euk = [n for n in names if ncbi.get(n, {}).get("domain") == "Eukaryota"]
    euk_ids = [ott[n] for n in euk if n in ott and ott[n] not in pruned]
    newick, _, _ = induced_subtree(euk_ids)
    ott_to_name = {v: k for k, v in ott.items()}
    (data / "tree_eukaryota.nwk").write_text(relabel(newick, ott_to_name) + "\n")

    pro = [n for n in names if ncbi.get(n, {}).get("domain") in ("Bacteria", "Archaea")]
    paths = {n: ncbi[n]["lineage"] + [n] for n in pro}
    (data / "tree_bacteria_archaea.nwk").write_text(cladogram(paths, set(pro)) + "\n")

    gtdb = cached_gtdb(data / "taxon.csv")
    with (data / "taxon.csv").open("w", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["ncbi_taxid", "scientific_name", "rank", "domain",
                      "ncbi_lineage", "gtdb_lineage", "ott_id", "ott_broken",
                      "ott_absent"])
        for name in names:
            rec = ncbi[name]
            ott_id = ott.get(name)
            # A name TNRS could not match at all is absent from the Open Tree backbone
            # just as surely as one Open Tree pruned. Without this, such a taxon is
            # written with both flags clear, drops off the tree, and check.py reports it
            # as a missing node rather than as an unplaceable taxon.
            absent = ott_id is None or ott_id in pruned
            out.writerow([rec["taxid"], name, rec["rank"], rec["domain"],
                          rec["lineage_str"], gtdb.get(name), ott_id,
                          int(ott_id is not None and ott_id in broken),
                          int(absent)])
    n_absent = sum(1 for n in names if ott.get(n) is None or ott.get(n) in pruned)
    print(f"{len(euk)} eukaryote taxa, {len(pro)} bacterial/archaeal nodes, "
          f"{len(broken)} broken and {n_absent} absent on the Open Tree backbone, "
          f"{sum(1 for n in names if gtdb.get(n))} GTDB lineages carried forward")


if __name__ == "__main__":
    main()
