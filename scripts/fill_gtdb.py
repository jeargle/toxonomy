"""Fill taxon.gtdb_lineage from GTDB's published release files.

    uv run python scripts/fill_gtdb.py [--cache DIR]

GTDB's API is not used. The release's taxonomy tables (bac120_taxonomy.tsv.gz,
ar53_taxonomy.tsv.gz, about 10 MB together) are fetched from
data.gtdb.ecogenomic.org once per release, checked against the release's MD5SUM,
and cached under ~/.cache/toxonomy/gtdb/<version>/. A rerun in the same release
makes two tiny requests (VERSION.txt, MD5SUM.txt) and no downloads.

Only unambiguous matches are written, because GTDB renames and splits taxa:
  * domain   Bacteria / Archaea
  * species  the GTDB species with the same epithet whose genus label matches
             after dropping GTDB's suffix (Clostridium_P -> Clostridium); exactly
             one such species, or no match
  * genus    exactly one GTDB genus with that name after suffix-stripping
  * family   exactly one GTDB family with that name
Anything else is left null and listed, with the reason. A genus that GTDB has
split (Bacillus, Pseudomonas) is NOT guessed, since a placeholder genus row does
not say which part of the split its organism belongs to.

The release version is recorded in data/gtdb_release.txt, because GTDB lineages
change from release to release.
"""
import argparse
import csv
import gzip
import hashlib
import re
import time
from collections import defaultdict
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://data.gtdb.ecogenomic.org/releases/latest/"
FILES = ["bac120_taxonomy.tsv.gz", "ar53_taxonomy.tsv.gz"]
USER_AGENT = "toxonomy-catalog-builder (https://github.com/jeargle/toxonomy)"
PAUSE = 1.0  # seconds between requests to the data host
SESSION = requests.Session()
SESSION.headers["User-Agent"] = USER_AGENT


# ------------------------------------------------------------------ download
def get_text(name):
    """A small text file from the latest release."""
    resp = SESSION.get(BASE + name, timeout=60)
    resp.raise_for_status()
    time.sleep(PAUSE)
    return resp.text


def parse_md5sums(text):
    """{filename: md5} from MD5SUM.txt, tolerating './' and '*' path prefixes."""
    out = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2:
            out[parts[1].lstrip("*./")] = parts[0]
    return out


def md5_of(path):
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(name, dest):
    """Stream one release file to dest."""
    with SESSION.get(BASE + name, timeout=120, stream=True) as resp:
        resp.raise_for_status()
        with dest.open("wb") as handle:
            for chunk in resp.iter_content(1 << 20):
                handle.write(chunk)
    time.sleep(PAUSE)


def ensure_release(cache):
    """Download and verify the release files; return (version_text, [paths])."""
    version_text = get_text("VERSION.txt").strip()
    version = version_text.split()[0]
    sums = parse_md5sums(get_text("MD5SUM.txt"))
    folder = cache / version
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for name in FILES:
        path = folder / name
        if not path.exists() or md5_of(path) != sums[name]:
            download(name, path)
        if md5_of(path) != sums[name]:
            raise SystemExit(f"MD5 mismatch for {name}; delete {folder} and retry")
        paths.append(path)
    return version_text, paths


# ------------------------------------------------------------------ matching
def strip_suffix(label):
    """GTDB disambiguation suffix off a genus label: 'Clostridium_P' -> 'Clostridium'."""
    return re.sub(r"_[A-Z]+$", "", label)


class Index:
    """GTDB lineages looked up by species, genus and family."""

    def __init__(self, paths):
        self.species = {}
        self.by_epithet = defaultdict(set)
        self.genus = defaultdict(set)
        self.family = defaultdict(set)
        for path in paths:
            with gzip.open(path, "rt") as handle:
                for line in handle:
                    self.add(line.rstrip("\n").split("\t")[1])

    def add(self, lineage):
        ranks = lineage.split(";")
        species = ranks[6][3:]
        self.species[species] = lineage
        epithet = species.split(" ", 1)[1] if " " in species else ""
        self.by_epithet[(strip_suffix(ranks[5][3:]), epithet)].add(species)
        self.genus[strip_suffix(ranks[5][3:])].add(";".join(ranks[:6]))
        self.family[ranks[4][3:]].add(";".join(ranks[:5]))

    def match_species(self, name):
        if name in self.species:
            return self.species[name], "species (exact label)"
        genus, _, rest = name.partition(" ")
        found = self.by_epithet.get((genus, rest.split(" ")[0]), set())
        if len(found) == 1:
            return self.species[next(iter(found))], "species (genus suffix dropped)"
        return None, f"species: {len(found)} candidate GTDB species"

    def match_unique(self, table, name, rank):
        found = table.get(name, set())
        if len(found) == 1:
            return next(iter(found)), rank
        return None, f"{rank}: {len(found)} GTDB {rank} labels match"

    def lookup(self, name, rank):
        """(lineage or None, how-or-why) for one catalog taxon."""
        if name in ("Bacteria", "Archaea"):
            return f"d__{name}", "domain"
        if rank in ("species", "subspecies", "strain") and " " in name:
            return self.match_species(name)
        if rank == "genus":
            return self.match_unique(self.genus, name, "genus")
        if rank == "family":
            return self.match_unique(self.family, name, "family")
        return None, f"rank {rank!r} not handled"


# ------------------------------------------------------------------ taxon.csv
def fill(taxon_csv, index):
    """Rewrite taxon.csv with gtdb_lineage filled; return [(name, why)] left null."""
    with taxon_csv.open(newline="") as handle:
        reader = csv.DictReader(handle)
        fields, rows = reader.fieldnames, list(reader)
    unmatched = []
    for row in rows:
        if row["domain"] not in ("Bacteria", "Archaea"):
            continue
        lineage, how = index.lookup(row["scientific_name"], row["rank"])
        row["gtdb_lineage"] = lineage or ""
        if lineage is None:
            unmatched.append((row["scientific_name"], how))
    with taxon_csv.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return unmatched


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cache", type=Path,
                        default=Path.home() / ".cache" / "toxonomy" / "gtdb")
    args = parser.parse_args()
    version_text, paths = ensure_release(args.cache)
    unmatched = fill(ROOT / "data" / "taxon.csv", Index(paths))
    (ROOT / "data" / "gtdb_release.txt").write_text(" ".join(version_text.split()) + "\n")
    total = sum(1 for r in csv.DictReader((ROOT / "data" / "taxon.csv").open())
                if r["domain"] in ("Bacteria", "Archaea"))
    print(f"GTDB {version_text.split()[0]}: {total - len(unmatched)} of {total} "
          f"bacterial/archaeal taxa filled")
    for name, why in unmatched:
        print(f"  left null: {name} - {why}")


if __name__ == "__main__":
    main()
