"""Integrity checks for the toxonomy catalog.

The database build already enforces foreign keys, so this covers what SQL
cannot: that the Newick backbones parse, that every producer is addressable on
the tree for its domain, that the facet vocabulary has not drifted, that protein
family or fold labels and their accessions are consistent, and that the target
range and susceptibility layers agree with each other, and that group lists and
biosynthetic-gene rows point at real entities and producers.

Exit status is 1 if any check fails, so CI stops on a bad commit.
"""
import csv
import re
from collections import defaultdict
import sys
from pathlib import Path

from Bio import Phylo

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TREE_OF_DOMAIN = {"Eukaryota": "tree_eukaryota.nwk",
                  "Bacteria": "tree_bacteria_archaea.nwk",
                  "Archaea": "tree_bacteria_archaea.nwk"}
FACETS = {"chemical_nature", "molecular_target", "mode_of_action", "delivery",
          "self_protection", "antagonist_relation", "mobility_context",
          "distribution_pattern"}


def rows(name):
    """Rows of data/<name>.csv as dicts."""
    with (DATA / name).open(newline="") as handle:
        return list(csv.DictReader(handle))


def tree_labels(fname):
    """Every labelled node in a Newick file, tips and internal alike."""
    tree = Phylo.read(str(DATA / fname), "newick")
    return {c.name for c in tree.find_clades() if c.name}


def check_not_empty(problems):
    """A table that silently lost its rows should fail, not pass."""
    required = ["entity.csv", "cv_term.csv", "entity_facet.csv", "producer.csv",
                "taxon.csv", "reference.csv"]
    for name in required:
        if not (DATA / name).exists():
            problems.append(f"{name}: missing")
        elif not rows(name):
            problems.append(f"{name}: no data rows")


def check_vocabulary(problems):
    """Facet names are in the fixed set, every used term is defined, parents are sound.

    The vocabulary is a forest: parent_id points at another term of the same facet, and
    following parents must terminate. A parent counts as used when any term below it is
    used, so that a container term such as mt.ribosome is not reported as an orphan.
    """
    terms = rows("cv_term.csv")
    defined = {t["term_id"] for t in terms}
    bad_facets = {t["facet"] for t in terms} - FACETS
    if bad_facets:
        problems.append(f"cv_term: unknown facet(s) {sorted(bad_facets)}")
    used = {r["term_id"] for r in rows("entity_facet.csv")}
    missing = used - defined
    if missing:
        problems.append(f"entity_facet: undefined term(s) {sorted(missing)}")

    parent = {t["term_id"]: t.get("parent_id") or None for t in terms}
    facet_of = {t["term_id"]: t["facet"] for t in terms}
    for tid, par in sorted(parent.items()):
        if par is None:
            continue
        if par not in defined:
            problems.append(f"cv_term: {tid} has undefined parent {par!r}")
        elif facet_of[par] != facet_of[tid]:
            problems.append(f"cv_term: {tid} ({facet_of[tid]}) has parent {par} "
                            f"in another facet ({facet_of[par]})")
        elif par == tid:
            problems.append(f"cv_term: {tid} is its own parent")
    for tid in sorted(defined):
        seen, cur = [], tid
        while cur is not None and cur in parent:
            if cur in seen:
                problems.append(f"cv_term: parent cycle {' -> '.join(seen + [cur])}")
                break
            seen.append(cur)
            cur = parent[cur]
            if parent.get(cur) not in defined and parent.get(cur) is not None:
                break

    children = defaultdict(list)
    for tid, par in parent.items():
        if par in defined:
            children[par].append(tid)

    def covered(tid):
        """True when this term or any term below it carries an entity."""
        stack, seen = [tid], set()
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            if cur in used:
                return True
            stack.extend(children.get(cur, ()))
        return False

    orphan = {t for t in defined if not covered(t)}
    if orphan:
        print(f"note: {len(orphan)} vocabulary term(s) defined but unused")
    if children:
        print(f"note: {len(children)} vocabulary term(s) have children; "
              f"{sum(len(v) for v in children.values())} term(s) roll up")


def check_taxa(problems):
    """Every producer resolves to a taxon row and a node on its domain tree.

    Eukaryotes flagged ott_broken or ott_absent cannot be placed: the Open Tree
    induced subtree is their only backbone, so they are reported as unplaceable
    rather than failed. Bacteria and Archaea always get a node in the NCBI
    cladogram, so a missing label there is a real failure.
    """
    taxa = {t["scientific_name"]: t for t in rows("taxon.csv")}
    unplaceable = []
    labels = {d: tree_labels(f) for d, f in TREE_OF_DOMAIN.items()
              if (DATA / f).exists()}
    for row in rows("producer.csv"):
        name = row["taxon_name"]
        record = taxa.get(name)
        if record is None:
            problems.append(f"producer: {name!r} has no taxon row")
            continue
        if record["ncbi_taxid"] != row["ncbi_taxid"]:
            problems.append(f"producer: {name!r} taxid disagrees with taxon.csv")
        domain = record["domain"]
        if domain not in labels or name in labels[domain]:
            continue
        flagged = record.get("ott_broken") == "1" or record.get("ott_absent") == "1"
        if domain == "Eukaryota" and flagged:
            unplaceable.append(name)
        else:
            problems.append(f"producer: {name!r} is not a node on the {domain} tree")
    if unplaceable:
        print(f"note: {len(set(unplaceable))} taxon/taxa unplaceable on a backbone: "
              f"{', '.join(sorted(set(unplaceable)))}")


def check_references(problems):
    """Every ref_id cited anywhere exists in reference.csv."""
    known = {r["ref_id"] for r in rows("reference.csv")}
    sources = {"producer.csv": "ref_id", "immunity.csv": "ref_id",
               "counter_adaptation.csv": "ref_id", "entity_reference.csv": "ref_id",
               "entity_facet.csv": "ref_id", "target_range.csv": "ref_id",
               "susceptibility.csv": "ref_id", "biosynthetic_gene.csv": "ref_id"}
    for fname, column in sources.items():
        if not (DATA / fname).exists():
            continue
        for row in rows(fname):
            value = row.get(column)
            if value and value not in known:
                problems.append(f"{fname}: unknown ref_id {value!r}")


def check_folds(problems):
    """Fold labels are the join key; accessions are evidence under them.

    A malformed accession, a repeated (entity, fold) pair, or one accession
    attached to two different labels is a failure. A label that joins two
    domains with '+' is only a note, since it hides the shared component that
    a convergence query would need; split it into one row per domain.
    """
    if not (DATA / "homology.csv").exists():
        return
    patterns = {"interpro_acc": r"IPR\d{6}", "pfam_acc": r"PF\d{5}"}
    seen, label_of = set(), {}
    for row in rows("homology.csv"):
        key = (row["entity_id"], row["fold"])
        if key in seen:
            problems.append(f"homology: duplicate row {key}")
        seen.add(key)
        for column, pattern in patterns.items():
            value = row[column]
            if value and not re.fullmatch(pattern, value):
                problems.append(f"homology: {row['entity_id']} malformed {column} {value!r}")
        acc = row["interpro_acc"]
        if acc and label_of.setdefault(acc, row["fold"]) != row["fold"]:
            problems.append(f"homology: {acc} is labelled both {label_of[acc]!r} and {row['fold']!r}")
    composite = sorted({r["entity_id"] for r in rows("homology.csv") if " + " in r["fold"]})
    if composite:
        print(f"note: {len(composite)} composite fold label(s) not split by domain: {', '.join(composite)}")


def clade_registry(problems):
    """data/clade.csv keyed by taxid, with its lineage path including the clade."""
    registry = {}
    for row in rows("clade.csv"):
        registry[row["ncbi_taxid"]] = row
        lineage = (row["ncbi_lineage"] or "").split("; ") if row["ncbi_lineage"] else []
        row["path"] = [p for p in lineage if p] + [row["scientific_name"]]
    names = [r["scientific_name"] for r in registry.values()]
    if len(set(names)) != len(names):
        problems.append("clade: duplicate scientific_name")
    return registry


def check_target_layers(problems):
    """The two target layers: range rows per target term, susceptibility per entity.

    Both reference clades in data/clade.csv rather than taxon.csv, which holds
    producer organisms and feeds distribution scoring. A susceptibility row must
    belong to a target the entity actually carries, and must not contradict the
    range rows for that target.
    """
    if not (DATA / "susceptibility.csv").exists():
        return
    clades = clade_registry(problems)
    targets = {t["term_id"] for t in rows("cv_term.csv") if t["facet"] == "molecular_target"}
    facets = {(f["entity_id"], f["term_id"]) for f in rows("entity_facet.csv")}
    entities = {e["entity_id"] for e in rows("entity.csv")}
    presence = {}
    for row in rows("target_range.csv"):
        if row["term_id"] not in targets:
            problems.append(f"target_range: {row['term_id']!r} is not a molecular_target term")
        if row["ncbi_taxid"] not in clades:
            problems.append(f"target_range: taxid {row['ncbi_taxid']} has no clade row")
        presence[(row["term_id"], row["ncbi_taxid"])] = row["presence"]
    uncovered = set()
    for row in rows("susceptibility.csv"):
        key = (row["entity_id"], row["term_id"])
        if row["entity_id"] not in entities:
            problems.append(f"susceptibility: unknown entity {row['entity_id']!r}")
        elif key not in facets:
            problems.append(f"susceptibility: {row['entity_id']!r} has no "
                            f"{row['term_id']!r} facet row to be susceptible through")
        if row["term_id"] not in targets:
            problems.append(f"susceptibility: {row['term_id']!r} is not a molecular_target term")
        if row["ncbi_taxid"] not in clades:
            problems.append(f"susceptibility: taxid {row['ncbi_taxid']} has no clade row")
            continue
        recorded = presence.get((row["term_id"], row["ncbi_taxid"]))
        name = clades[row["ncbi_taxid"]]["scientific_name"]
        if row["status"] == "no_target" and recorded == "present":
            problems.append(f"susceptibility: {row['entity_id']} says {row['term_id']} is absent "
                            f"from {name}, target_range says present")
        if row["status"] in ("susceptible", "insensitive") and recorded == "absent":
            problems.append(f"susceptibility: {row['entity_id']} acts on {row['term_id']} in "
                            f"{name}, target_range says the target is absent there")
        if row["term_id"] not in presence_terms(presence):
            uncovered.add(row["term_id"])
    if uncovered:
        print(f"note: {len(uncovered)} target(s) with susceptibility rows but no range rows: "
              f"{', '.join(sorted(uncovered))}")
    leads = [r for r in rows("susceptibility.csv") if r["status"] == "insensitive"]
    known = {(c["entity_id"], c["taxon_name"]) for c in rows("counter_adaptation.csv")}
    open_leads = [r for r in leads
                  if (r["entity_id"], clades.get(r["ncbi_taxid"], {}).get("scientific_name")) not in known]
    if open_leads:
        print(f"note: {len(open_leads)} insensitive clade(s) with no counter-adaptation "
              "mechanism recorded")


def presence_terms(presence):
    """Target terms that have at least one range row."""
    return {term for term, _ in presence}


def check_self_protection(problems):
    """'None required' claims the producer lacks the target: test that against the ranges.

    A producer sits inside a clade when that clade appears on its NCBI lineage, so
    the test is a prefix match on taxon.ncbi_lineage, with no tree needed. Reported
    as a note, not a failure: a target can be present in a clade and still absent
    from one species in it, which is exactly what a susceptibility row is for.
    """
    if not (DATA / "target_range.csv").exists():
        return
    none_term = {t["term_id"] for t in rows("cv_term.csv")
                 if t["facet"] == "self_protection" and t["term"] == "none required"}
    if not none_term:
        return
    claims = {f["entity_id"] for f in rows("entity_facet.csv") if f["term_id"] in none_term}
    if not claims:
        return
    clades = clade_registry(problems)
    present = defaultdict(set)
    for row in rows("target_range.csv"):
        if row["presence"] == "present" and row["ncbi_taxid"] in clades:
            present[row["term_id"]].add(clades[row["ncbi_taxid"]]["scientific_name"])
    targets = defaultdict(set)
    for f in rows("entity_facet.csv"):
        if f["entity_id"] in claims and f["term_id"] in present:
            targets[f["entity_id"]].add(f["term_id"])
    taxa = {t["scientific_name"]: t for t in rows("taxon.csv")}
    exempt = {"sequestered", "symbiont_derived"}
    flagged = []
    for row in rows("producer.csv"):
        if row["entity_id"] not in targets or row.get("provenance") in exempt:
            continue
        record = taxa.get(row["taxon_name"])
        if not record:
            continue
        lineage = {p for p in (record["ncbi_lineage"] or "").split("; ") if p}
        lineage.add(row["taxon_name"])
        for term in sorted(targets[row["entity_id"]]):
            inside = sorted(present[term] & lineage)
            if inside:
                flagged.append(f"{row['entity_id']}/{row['taxon_name']} inside {inside[0]} "
                               f"for {term}")
    if flagged:
        print(f"note: {len(flagged)} 'none required' claim(s) whose producer sits inside the "
              f"target's recorded range: {'; '.join(sorted(set(flagged)))}")


def check_groups(problems):
    """Groups are lists of real entities: every member exists, none repeats, none is empty.

    A group is deliberately loose (no facets, no required citations), so the one thing it
    must get right is its list. A group with a single member is a note, not a failure.
    """
    if not (DATA / "entity_group.csv").exists():
        return
    entities = {r["entity_id"] for r in rows("entity.csv")}
    groups = {r["group_id"] for r in rows("entity_group.csv")}
    seen, size = set(), defaultdict(int)
    for row in rows("entity_group_member.csv"):
        key = (row["group_id"], row["entity_id"])
        if row["group_id"] not in groups:
            problems.append(f"entity_group_member: unknown group {row['group_id']!r}")
        if row["entity_id"] not in entities:
            problems.append(f"entity_group_member: {key[0]} lists unknown entity {key[1]!r}")
        if key in seen:
            problems.append(f"entity_group_member: duplicate row {key}")
        seen.add(key)
        size[row["group_id"]] += 1
    for gid in sorted(groups):
        if size[gid] == 0:
            problems.append(f"entity_group: {gid} has no members")
        elif size[gid] == 1:
            print(f"note: group {gid} has a single member")


def check_genes(problems):
    """Each gene row belongs to a recorded producer; report steps that split an entity.

    A biosynthetic gene is evidence about one producer, so its (entity, taxon) pair must
    exist in producer.csv. If two producers of one entity use different enzyme families at
    the same pathway step, the entity may be two origins under one name; that is listed
    for review, not failed, because the boundary is a judgement.
    """
    if not (DATA / "biosynthetic_gene.csv").exists():
        return
    producers = {(r["entity_id"], r["ncbi_taxid"]) for r in rows("producer.csv")}
    families = defaultdict(set)
    for row in rows("biosynthetic_gene.csv"):
        if (row["entity_id"], row["ncbi_taxid"]) not in producers:
            problems.append(f"biosynthetic_gene: {row['gene']} ({row['entity_id']}, taxid "
                            f"{row['ncbi_taxid']}) is not a producer of that entity")
        families[(row["entity_id"], row["pathway_step"])].add(row["enzyme_family"])
    split = sorted(f"{e} at '{step}'" for (e, step), fams in families.items() if len(fams) > 1)
    if split:
        print(f"note: {len(split)} step(s) use more than one enzyme family inside one entity: "
              + "; ".join(split))


def main():
    problems = []
    check_not_empty(problems)
    if problems:
        for problem in problems:
            print(f"FAIL {problem}")
        return 1
    check_vocabulary(problems)
    check_taxa(problems)
    check_references(problems)
    check_folds(problems)
    check_target_layers(problems)
    check_self_protection(problems)
    check_groups(problems)
    check_genes(problems)
    for problem in problems:
        print(f"FAIL {problem}")
    if problems:
        print(f"\n{len(problems)} problem(s)")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
