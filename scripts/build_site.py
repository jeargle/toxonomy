"""Render toxonomy.db as a static, browsable website.

    uv run python scripts/build_site.py [toxonomy.db] [_site]

Every link is relative, so the output works from GitHub Pages under /toxonomy/
and opened straight from disk. The page set:

    index.html            filterable entity table
    entity/<id>.html      one page per entity
    term/<term_id>.html   one page per vocabulary term; a target also gets its range
                          and the entities recorded as reaching or missing it
    facets.html           the eight facets and their terms
    folds.html            protein families and folds, with the entities and producer domains under each
    taxa.html             producer taxa by domain, made versus carried
    references.html       every reference, with the entities that cite it
    about.html            conventions and how to read the pages
    toxonomy.db, toxonomy.json   downloads

Distribution scores come from scripts/reconcile.py, so the site and CI can
never disagree about them.
"""
import html
import json
import shutil
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reconcile  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/jeargle/toxonomy"
FACETS = ["chemical_nature", "molecular_target", "mode_of_action", "delivery",
          "self_protection", "antagonist_relation", "mobility_context",
          "distribution_pattern"]
DOMAINS = ["Bacteria", "Archaea", "Eukaryota", "Virus"]
FACET_QUESTIONS = {
    "chemical_nature": "What kind of molecule is it?",
    "molecular_target": "What does it attack?",
    "mode_of_action": "How does it act?",
    "delivery": "How does it reach the target?",
    "self_protection": "How does the producer survive it?",
    "antagonist_relation": "Who is it aimed at?",
    "mobility_context": "Where is it encoded?",
    "distribution_pattern": "How is it distributed on the species tree?",
}
FACETS_INTRO = """<p>A <b>facet</b> is one independent way of describing a molecule: what it is made
of, what it attacks, how it acts, and so on. A traditional classification is a single tree, which
forces a choice of what to split on first (producer, chemistry or target) and makes every later
question depend on that choice. A faceted scheme makes no such choice. Each entity takes values on
all eight facets independently, and may take several values on one facet (a toxin can have two
targets). Facets can then be combined freely, as in &ldquo;pore-forming toxins that attack
membranes, made in both Bacteria and Eukaryota&rdquo;, which is what the filters on the
<a href="index.html">Entities</a> page do.</p>
<p>Each facet uses a <b>controlled vocabulary</b>: a fixed list of terms, so that two entities
with the same target are labelled identically. Where a public ontology has a term (Gene Ontology,
ChEBI, InterPro), the term carries its accession; terms marked <i>local</i> were defined here
because no public term fits. Producer lineage is not a facet: it is recorded on every producer row,
with whether that organism makes the molecule de novo or only carries it, and the computed
distribution compares the two.</p>"""
NAV = [("index.html", "Entities"), ("facets.html", "Facets"), ("folds.html", "Protein families &amp; folds"),
       ("groups.html", "Groups"), ("taxa.html", "Taxa"), ("references.html", "References"), ("about.html", "About")]
CARRIED = {"horizontally_acquired", "sequestered", "symbiont_derived"}


# ------------------------------------------------------------------ helpers
def esc(value):
    """HTML-escape, rendering None as an empty string."""
    return "" if value is None else html.escape(str(value))


def label(facet):
    """'molecular_target' -> 'Molecular target'."""
    return facet.replace("_", " ").capitalize()


def slug(text):
    """A stable anchor id from free text."""
    keep = [c.lower() if c.isalnum() else "-" for c in text]
    return "-".join(p for p in "".join(keep).split("-") if p)


def clean_pmid(pmid):
    """PMIDs that went through a float column arrive as '41441611.0'."""
    if pmid is None:
        return None
    text = str(pmid)
    return text[:-2] if text.endswith(".0") else text


def rows(conn, sql, *args):
    """All rows of a query as dicts."""
    return [dict(r) for r in conn.execute(sql, args)]


def table(headers, body_rows, cls=""):
    """An HTML table; body_rows are lists of already-escaped cell HTML."""
    if not body_rows:
        return '<p class="none">None recorded.</p>'
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
                   for r in body_rows)
    return f'<table class="{cls}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def domain_tag(domain):
    """A coloured badge for a producer domain."""
    if not domain:
        return ""
    return f'<span class="dom dom-{esc(domain.lower())}">{esc(domain)}</span>'


# ------------------------------------------------------------------ loading
def load(conn):
    """Everything the pages need, indexed for lookup."""
    d = {"entities": rows(conn, "SELECT * FROM entity ORDER BY name COLLATE NOCASE"),
         "terms": {t["term_id"]: t for t in rows(conn, "SELECT * FROM cv_term")},
         "refs": {r["ref_id"]: r for r in rows(conn, "SELECT * FROM reference")},
         "taxa": {t["scientific_name"]: t for t in rows(conn, "SELECT * FROM taxon")}}
    d["by_entity"] = {name: group(rows(conn, f"SELECT * FROM {name}"))
                      for name in ["entity_facet", "producer", "homology", "immunity",
                                   "counter_adaptation", "entity_reference",
                                   "susceptibility", "biosynthetic_gene"]}
    d["clades"] = {str(c["ncbi_taxid"]): c for c in rows(conn, "SELECT * FROM clade")}
    d["target_range"] = rows(conn, "SELECT * FROM target_range")
    d["scores"] = {s["entity_id"]: s for s in reconcile.score_all()}
    d["names"] = {e["entity_id"]: e["name"] for e in d["entities"]}
    load_groups(conn, d)
    return d


def load_groups(conn, d):
    """Group lists, each entity's groups, per-step enzyme families, and taxid names."""
    d["groups"] = rows(conn, "SELECT * FROM entity_group ORDER BY name COLLATE NOCASE")
    by_id = {g["group_id"]: g for g in d["groups"]}
    d["members"], d["entity_groups"] = defaultdict(list), defaultdict(list)
    for m in rows(conn, "SELECT * FROM entity_group_member"):
        d["members"][m["group_id"]].append(m)
        d["entity_groups"][m["entity_id"]].append(by_id[m["group_id"]])
    d["group_steps"] = rows(conn, "SELECT * FROM v_group_steps ORDER BY pathway_step, entity_id")
    d["taxid_name"] = {t["ncbi_taxid"]: t["scientific_name"] for t in d["taxa"].values()}


def group(records):
    """Group rows by entity_id."""
    out = defaultdict(list)
    for r in records:
        out[r["entity_id"]].append(r)
    return out


def facet_terms(d, entity_id):
    """{facet: [(term row, ref_id)]} for one entity, in vocabulary order."""
    out = defaultdict(list)
    for ef in d["by_entity"]["entity_facet"].get(entity_id, []):
        term = d["terms"][ef["term_id"]]
        out[term["facet"]].append((term, ef["ref_id"]))
    for facet in out:
        out[facet].sort(key=lambda pair: pair[0]["term"].lower())
    return out


def made_domains(d, entity_id):
    """Producer domains among de novo (or ambiguous) producers only."""
    prods = d["by_entity"]["producer"].get(entity_id, [])
    return sorted({p["domain"] for p in prods
                   if p["domain"] and p["provenance"] not in CARRIED})


# ------------------------------------------------------------------ links
def ref_link(d, ref_id, root):
    """Citation text linked to its reference entry; '' when uncited."""
    if not ref_id:
        return ""
    ref = d["refs"].get(ref_id)
    text = ref["citation"] if ref else ref_id
    return f'<a href="{root}references.html#{esc(ref_id)}">{esc(text)}</a>'


def term_link(term, root):
    return f'<a href="{root}term/{esc(term["term_id"])}.html">{esc(term["term"])}</a>'


def entity_link(d, entity_id, root):
    return f'<a href="{root}entity/{esc(entity_id)}.html">{esc(d["names"][entity_id])}</a>'


def external_ids(rec):
    """Links out to DOI and PubMed for a reference row."""
    out = []
    if rec.get("doi"):
        out.append(f'<a href="https://doi.org/{esc(rec["doi"])}">doi:{esc(rec["doi"])}</a>')
    pmid = clean_pmid(rec.get("pmid"))
    if pmid:
        out.append(f'<a href="https://pubmed.ncbi.nlm.nih.gov/{esc(pmid)}/">PMID {esc(pmid)}</a>')
    return " · ".join(out)


def fold_links(h):
    """InterPro / Pfam links for a homology row."""
    out = []
    if h.get("interpro_acc"):
        acc = esc(h["interpro_acc"])
        out.append(f'<a href="https://www.ebi.ac.uk/interpro/entry/InterPro/{acc}/">{acc}</a>')
    if h.get("pfam_acc"):
        acc = esc(h["pfam_acc"])
        out.append(f'<a href="https://www.ebi.ac.uk/interpro/entry/pfam/{acc}/">{acc}</a>')
    return " ".join(out)


# ------------------------------------------------------------------ layout
def page(title, body, root, active=""):
    """Wrap a body in the shared header, nav and footer."""
    nav = "".join(
        f'<a href="{root}{href}"{" class=on" if href == active else ""}>{text}</a>'
        for href, text in NAV)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · toxonomy</title>
<link rel="stylesheet" href="{root}style.css"></head>
<body><header><a class="brand" href="{root}index.html">toxonomy</a><nav>{nav}</nav></header>
<main>{body}</main>
<footer>Generated from the CSVs in <a href="{REPO_URL}">{REPO_URL.removeprefix("https://")}</a>.
Absence in this catalog means <em>not recorded</em>, never <em>surveyed and absent</em>.
Catalog data <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>, code MIT.</footer>
</body></html>
"""


def write(out_dir, rel, text):
    path = out_dir / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


# ------------------------------------------------------------------ entity pages
def score_html(score):
    """The computed distribution block for an entity."""
    if not score:
        return '<p class="none">No producer on a backbone; not scored.</p>'
    cov = "–" if score["coverage"] is None else f'{score["coverage"]:.2f}'
    taxa = "taxon" if score["n"] == 1 else "taxa"
    parts = [f'<b>{esc(score["pattern"])}</b>',
             f'{score["n"]} producer {taxa} on the backbone',
             f"coverage of MRCA clade {cov}"]
    if score["domains"]:
        parts.append("made in " + " ".join(domain_tag(x) for x in score["domains"]))
    if score["carried_by"]:
        parts.append("carried, not made, by " + esc(", ".join(score["carried_by"])))
    return "<p>" + "; ".join(parts) + ".</p>"


def fold_domains(d, entity_id):
    """Domains of de novo producers across every entity sharing a fold with this one."""
    folds = {h["fold"] for h in d["by_entity"]["homology"].get(entity_id, [])}
    mates = {eid for eid, hs in d["by_entity"]["homology"].items()
             if any(h["fold"] in folds for h in hs)}
    return {x for eid in mates for x in made_domains(d, eid)}


def assertion_note(d, entity_id):
    """Say how far the rows support a pan-domain facet asserted from the literature."""
    asserted = {t["term"] for t, _ in facet_terms(d, entity_id).get("distribution_pattern", [])}
    if "pan-domain" not in asserted or len(made_domains(d, entity_id)) > 1:
        return ""
    if len(fold_domains(d, entity_id)) > 1:
        return ('<p class="meta">The <code>pan-domain</code> facet is supported at the level of '
                "its protein family or fold: entities sharing it are made in more than one "
                "domain.</p>")
    return ('<p class="uncited">The <code>pan-domain</code> facet is asserted from the '
            "literature; neither this entity's producer rows nor the entities sharing its "
            "protein family or fold span more than one domain.</p>")


def facets_section(d, entity_id, root):
    terms = facet_terms(d, entity_id)
    body = []
    for facet in FACETS:
        for term, ref_id in terms.get(facet, []):
            src = ref_link(d, ref_id, root) or '<span class="uncited">uncited</span>'
            body.append([label(facet), term_link(term, root), src])
    return table(["Facet", "Term", "Source"], body, "facets")


def producers_section(d, entity_id, root):
    body = []
    for p in d["by_entity"]["producer"].get(entity_id, []):
        taxon = f'<a href="{root}taxa.html#{slug(p["taxon_name"])}"><i>{esc(p["taxon_name"])}</i></a>'
        prov = esc(p["provenance"].replace("_", " "))
        body.append([taxon, domain_tag(p["domain"]), prov, esc(p["lineage_note"]),
                     ref_link(d, p["ref_id"], root)])
    return table(["Taxon", "Domain", "Provenance", "Lineage", "Source"], body)


def folds_section(d, entity_id, root):
    body = [[f'<a href="{root}folds.html#{slug(h["fold"])}">{esc(h["fold"])}</a>',
             fold_links(h), esc(h["note"])]
            for h in d["by_entity"]["homology"].get(entity_id, [])]
    return table(["Protein family or fold", "Accessions", "Note"], body)


def immunity_section(d, entity_id, root):
    body = [[esc(i["immunity_name"]), esc(i["immunity_fold"]),
             esc((i["mechanism"] or "").replace("_", " ")), ref_link(d, i["ref_id"], root)]
            for i in d["by_entity"]["immunity"].get(entity_id, [])]
    return table(["Name", "Protein family or fold", "Mechanism", "Source"], body)


def counter_section(d, entity_id, root):
    body = [[f'<i>{esc(c["taxon_name"])}</i>', esc((c["mechanism"] or "").replace("_", " ")),
             esc(c["note"]), ref_link(d, c["ref_id"], root)]
            for c in d["by_entity"]["counter_adaptation"].get(entity_id, [])]
    return table(["Target lineage", "Mechanism", "Note", "Source"], body)


def refs_section(d, entity_id, root):
    body = []
    for er in d["by_entity"]["entity_reference"].get(entity_id, []):
        ref = d["refs"].get(er["ref_id"], {})
        body.append([esc(er["role"]), ref_link(d, er["ref_id"], root),
                     esc(ref.get("title")), external_ids(ref)])
    return table(["Role", "Citation", "Title", "Links"], body)


STATUS_LABEL = {"susceptible": "susceptible", "insensitive": "insensitive",
                "no_target": "target absent"}
EVIDENCE_LABEL = {"purified_target": "purified target assay",
                  "cell_or_organism": "cell or organism assay",
                  "observational": "observational",
                  "sequence_inference": "inferred from sequence"}


def clade_path(d, taxid):
    """Ancestor path of a clade, ending in the clade itself."""
    c = d["clades"].get(str(taxid)) or d["clades"].get(taxid)
    if not c:
        return []
    lineage = [p for p in (c["ncbi_lineage"] or "").split("; ") if p]
    return lineage + [c["scientific_name"]]


def common_ancestor(d, taxids):
    """Deepest clade every taxid sits in: the shared prefix of their paths."""
    paths = [clade_path(d, t) for t in taxids]
    if not paths or not all(paths):
        return ""
    shared = []
    for step in zip(*paths):
        if len(set(step)) > 1:
            break
        shared.append(step[0])
    return shared[-1] if shared else ""


def clade_name(d, taxid):
    c = d["clades"].get(str(taxid)) or d["clades"].get(taxid)
    return c["scientific_name"] if c else str(taxid)


def range_section(d, term_id, root):
    """Layer 1 for one target term: where the target itself exists."""
    rng = [r for r in d["target_range"] if r["term_id"] == term_id]
    if not rng:
        return '<p class="none">Not recorded.</p>'
    present = [r["ncbi_taxid"] for r in rng if r["presence"] == "present"]
    mrca = common_ancestor(d, present) if present else ""
    body = [[esc(clade_name(d, r["ncbi_taxid"])), esc(r["presence"]),
             esc(r["note"] or ""), ref_link(d, r["ref_id"], root)] for r in rng]
    out = table(["Clade", "Target", "Note", "Source"], body)
    if mrca and len(present) > 1:
        out += (f'<p class="meta">Shared ancestor of the clades recorded as carrying it: '
                f'<b>{esc(mrca)}</b>. That is a lower bound over the clades this catalog '
                f'records, not a dated origin.</p>')
    return out


def susceptibility_section(d, entity_id, root):
    """Layer 2 for one entity: which clades it actually affects, per target."""
    rows_ = d["by_entity"]["susceptibility"].get(entity_id, [])
    if not rows_:
        return '<p class="none">None recorded.</p>'
    body = []
    for r in sorted(rows_, key=lambda r: (r["term_id"], clade_name(d, r["ncbi_taxid"]))):
        term = d["terms"].get(r["term_id"])
        target = term_link(term, root) if term else esc(r["term_id"])
        body.append([target, esc(clade_name(d, r["ncbi_taxid"])),
                     f'<span class="st st-{esc(r["status"])}">'
                     f'{esc(STATUS_LABEL.get(r["status"], r["status"]))}</span>',
                     esc(EVIDENCE_LABEL.get(r["evidence"], r["evidence"])),
                     esc(r["note"] or ""), ref_link(d, r["ref_id"], root)])
    return (table(["Target", "Clade", "Effect", "Evidence", "Note", "Source"], body)
            + '<p class="meta">Recorded clades only. An absent clade means nothing has been '
              'recorded for it, not that the entity has no effect there.</p>')


def target_susceptibility(d, term_id, root):
    """Layer 2 seen from the target: who each entity reaches through this target."""
    rows_ = [r for rs in d["by_entity"]["susceptibility"].values() for r in rs
             if r["term_id"] == term_id]
    if not rows_:
        return '<p class="none">None recorded.</p>'
    body = [[entity_link(d, r["entity_id"], root), esc(clade_name(d, r["ncbi_taxid"])),
             f'<span class="st st-{esc(r["status"])}">'
             f'{esc(STATUS_LABEL.get(r["status"], r["status"]))}</span>',
             esc(EVIDENCE_LABEL.get(r["evidence"], r["evidence"])),
             ref_link(d, r["ref_id"], root)]
            for r in sorted(rows_, key=lambda r: (d["names"].get(r["entity_id"], ""),
                                                  clade_name(d, r["ncbi_taxid"])))]
    return table(["Entity", "Clade", "Effect", "Evidence", "Source"], body)


def entity_page(d, e):
    root = "../"
    eid = e["entity_id"]
    aka = f'<p class="aka">Also: {esc(e["aka"])}</p>' if e["aka"] else ""
    sections = [("Facets", facets_section), ("Producers", producers_section),
                ("Susceptibility", susceptibility_section),
                ("Protein family or fold", folds_section),
                ("Biosynthetic genes", genes_section), ("Self-protection", immunity_section),
                ("Counter-adaptations", counter_section), ("References", refs_section)]
    body = [f'<h1>{esc(e["name"])}</h1>', aka,
            f'<p class="meta"><code>{esc(eid)}</code> · {esc(e["unit_type"].replace("_", " "))}</p>',
            groups_line(d, eid, root),
            f'<p>{esc(e["description"])}</p>',
            "<h2>Distribution, computed from producer rows</h2>",
            score_html(d["scores"].get(eid)), assertion_note(d, eid)]
    for title, fn in sections:
        body += [f"<h2>{title}</h2>", fn(d, eid, root)]
    return page(e["name"], "\n".join(body), root)



GENE_EVIDENCE = {"heterologous_or_in_vitro": "heterologous or in vitro assay",
                 "knockdown_or_knockout": "knockdown or knockout in the producer",
                 "expression_correlation": "expression correlation",
                 "sequence_inference": "sequence inference"}


def genes_section(d, entity_id, root):
    body = [[esc(g["gene"]), f'<i>{esc(d["taxid_name"].get(g["ncbi_taxid"], g["ncbi_taxid"]))}</i>',
             esc(g["pathway_step"]), esc(g["enzyme_family"]),
             esc(GENE_EVIDENCE.get(g["evidence"], g["evidence"])), esc(g["note"]),
             ref_link(d, g["ref_id"], root)]
            for g in d["by_entity"]["biosynthetic_gene"].get(entity_id, [])]
    return table(["Gene", "Producer", "Pathway step", "Enzyme family", "Evidence", "Note", "Source"], body)


def groups_line(d, entity_id, root):
    """The groups an entity belongs to, as links; '' when it is in none."""
    links = [f'<a href="{root}groups.html#{esc(g["group_id"])}">{esc(g["name"])}</a>'
             for g in d["entity_groups"].get(entity_id, [])]
    return f'<p class="meta">In group: {", ".join(links)}</p>' if links else ""


# ------------------------------------------------------------------ groups
KIND_LABEL = {"chemical_family": "chemical family", "producer_group": "producer group",
              "protein_family": "protein family", "convergence_group": "convergence group"}


def group_members_table(d, gid):
    body = []
    for m in d["members"][gid]:
        eid = m["entity_id"]
        score = d["scores"].get(eid)
        body.append([entity_link(d, eid, ""),
                     " ".join(domain_tag(x) for x in made_domains(d, eid)),
                     esc(score["pattern"]) if score else "not scored", esc(m["note"])])
    body.sort(key=lambda r: r[0].lower())
    return table(["Entity", "Made in", "Distribution (computed)", "Note"], body)


def divergent_steps(d, gid):
    """{step: {enzyme_family: [entity_id]}} for steps where members use more than one family."""
    by_step = defaultdict(lambda: defaultdict(list))
    for r in d["group_steps"]:
        if r["group_id"] == gid:
            by_step[r["pathway_step"]][r["enzyme_family"]].append(r["entity_id"])
    return {step: fams for step, fams in by_step.items() if len(fams) > 1}


def group_steps_block(d, gid):
    """Enzyme family per pathway step and member, plus a sentence for each divergent step."""
    steps = [r for r in d["group_steps"] if r["group_id"] == gid]
    if not steps:
        return ""
    body = [[esc(r["pathway_step"]), entity_link(d, r["entity_id"], ""), esc(r["enzyme_family"]),
             f'<i>{esc(r["producers"].replace(",", ", "))}</i>'] for r in steps]
    notes = []
    for step, fams in sorted(divergent_steps(d, gid).items()):
        parts = [f'{esc(f)} ({", ".join(esc(d["names"][e]) for e in ents)})'
                 for f, ents in sorted(fams.items())]
        notes.append(f"<li>At <b>{esc(step)}</b> the members use different enzyme families: "
                     + "; ".join(parts) + ".</li>")
    flag = f'<ul class="note">{"".join(notes)}</ul>' if notes else ""
    return ("<h3>Enzymes by pathway step</h3>"
            + table(["Pathway step", "Entity", "Enzyme family", "Producers"], body) + flag)


GROUPS_INTRO = """<p>A <b>group</b> is a named list of entities: a chemical family such as the
cardenolides, or a producer group such as cone-snail venom peptides. The <em>entity</em> stays the unit
of evidence, with one origin, its producers and its susceptibility rows. A group carries no facets
and no producers of its own, and its basis is stated in a line, so a loose grouping cannot be read as a
claim of common descent. Where members have biosynthetic-gene rows, the table under the group shows the
enzyme family each uses at each step, and says where they differ.</p>"""


def groups_page(d):
    body = ["<h1>Groups</h1>", GROUPS_INTRO]
    for g in d["groups"]:
        gid = g["group_id"]
        scope = f' <span class="n">{esc(g["scope"])}</span>' if g["scope"] else ""
        body += [f'<h2 id="{esc(gid)}">{esc(g["name"])} <span class="n">{len(d["members"][gid])}</span>'
                 f' <span class="n">{KIND_LABEL.get(g["kind"], g["kind"])}</span>{scope}</h2>',
                 f'<p>{esc(g["description"])}</p>', f'<p class="meta">Basis: {esc(g["basis"])}</p>',
                 group_members_table(d, gid), group_steps_block(d, gid)]
    return page("Groups", "\n".join(body), "", "groups.html")

# ------------------------------------------------------------------ index
def index_row(d, e):
    """One filterable row of the entity table."""
    eid = e["entity_id"]
    terms = facet_terms(d, eid)
    score = d["scores"].get(eid, {})
    cells = {f: "; ".join(t["term"] for t, _ in terms.get(f, []))
             for f in ["chemical_nature", "molecular_target", "mode_of_action"]}
    doms = made_domains(d, eid)
    attrs = {"chem": "|".join(t["term"] for t, _ in terms.get("chemical_nature", [])),
             "target": "|".join(t["term"] for t, _ in terms.get("molecular_target", [])),
             "domain": "|".join(doms), "pattern": score.get("pattern", "not scored"),
             "text": " ".join([e["name"], e["aka"] or "", e["description"] or "",
                               *cells.values()]).lower()}
    data = " ".join(f'data-{k}="{esc(v)}"' for k, v in attrs.items())
    return (f"<tr {data}><td>{entity_link(d, eid, '')}</td>"
            f"<td>{esc(cells['chemical_nature'])}</td><td>{esc(cells['molecular_target'])}</td>"
            f"<td>{esc(cells['mode_of_action'])}</td>"
            f"<td>{' '.join(domain_tag(x) for x in doms)}</td>"
            f"<td>{esc(attrs['pattern'])}</td></tr>")


def select(name, title, values):
    opts = "".join(f'<option value="{esc(v)}">{esc(v)}</option>' for v in sorted(values))
    return f'<label>{title} <select data-filter="{name}"><option value="">any</option>{opts}</select></label>'


def index_page(d, counts):
    def used(facet):
        return {t["term"] for t in d["terms"].values() if t["facet"] == facet}
    patterns = {s["pattern"] for s in d["scores"].values()} | {"not scored"}
    filters = "".join([
        '<label>Search <input type="search" data-filter="text" placeholder="name, target, mode…"></label>',
        select("chem", "Chemistry", used("chemical_nature")),
        select("target", "Target", used("molecular_target")),
        select("domain", "Made in", [x for x in DOMAINS if x != "Virus"]),
        select("pattern", "Distribution", patterns)])
    stats = " · ".join(f"{n} {k}" for k, n in counts.items())
    rows_html = "".join(index_row(d, e) for e in d["entities"])
    body = f"""<h1>Biological antagonists: what they are, what they attack, and who really makes them</h1>
<p class="lede">Protein toxins, specialized metabolites including antibiotics, and the defense
systems that deploy them. Each entry is classified by the molecule itself: what it is, what it
attacks, how it acts and how its producer survives it. Each is then traced to the organisms that
make it de novo, kept apart from those that only carry it because they sequester it from their
diet, host a symbiont that makes it, or acquired the genes horizontally. The producer's lineage is
recorded on every row but kept out of the classification, so that each molecule's distribution can
be tested against the species tree instead of assumed from it.</p>
<p class="meta">{stats}</p>
<div class="filters">{filters}</div>
<p class="meta"><span id="shown"></span></p>
<table id="entities" class="sortable"><thead><tr><th>Entity</th><th>Chemistry</th>
<th>Target</th><th>Mode of action</th><th>Made in</th><th>Distribution</th></tr></thead>
<tbody>{rows_html}</tbody></table>
<script src="filter.js"></script>"""
    return page("Entities", body, "", "index.html")


# ------------------------------------------------------------------ term and facet pages
def entities_with_term(d, term_id):
    return sorted({ef["entity_id"] for efs in d["by_entity"]["entity_facet"].values()
                   for ef in efs if ef["term_id"] == term_id},
                  key=lambda x: d["names"][x].lower())


def term_children(d, term_id):
    """Terms whose parent is this one, by name."""
    return sorted((t for t in d["terms"].values() if t.get("parent_id") == term_id),
                  key=lambda t: t["term"].lower())


def term_descendants(d, term_id):
    """This term and every term below it."""
    out, stack = [], [term_id]
    while stack:
        cur = stack.pop()
        out.append(cur)
        stack.extend(c["term_id"] for c in term_children(d, cur))
    return out


def entities_below_term(d, term_id):
    """Entities carrying this term or any term below it."""
    seen = set()
    for tid in term_descendants(d, term_id):
        seen.update(entities_with_term(d, tid))
    return sorted(seen, key=lambda x: d["names"][x].lower())


def term_ancestry(d, t, root):
    """'Part of' breadcrumb, outermost first."""
    chain, cur = [], d["terms"].get(t.get("parent_id"))
    while cur is not None:
        chain.append(term_link(cur, root))
        cur = d["terms"].get(cur.get("parent_id"))
    return (f'<p class="meta">Part of: {" &rarr; ".join(reversed(chain))}</p>'
            if chain else "")


def term_page(d, t):
    root = "../"
    ents = entities_with_term(d, t["term_id"])
    kids = term_children(d, t["term_id"])
    ext = esc(t["external_id"]) if t["external_id"] else ""
    src = f' ({esc(t["external_source"])}{" " + ext if ext else ""})' if t["external_source"] else ""
    body = [f'<p class="meta"><a href="{root}facets.html#{t["facet"]}">{label(t["facet"])}</a></p>',
            f'<h1>{esc(t["term"])}</h1>', f'<p>{esc(t["definition"])}{src}</p>',
            term_ancestry(d, t, root)]
    if kids:
        below = entities_below_term(d, t["term_id"])
        body += [f"<h2>{len(kids)} terms below this one</h2>",
                 table(["Term", "Entities"],
                       [[term_link(k, root), str(len(entities_below_term(d, k["term_id"])))]
                        for k in kids]),
                 f'<p class="meta">{len(below)} entities through this term and the terms '
                 f'below it.</p>']
    body += [f"<h2>{len(ents)} entities</h2>",
            table(["Entity", "Made in"],
                  [[entity_link(d, x, root), " ".join(domain_tag(y) for y in made_domains(d, x))]
                   for x in ents])]
    if t["facet"] == "molecular_target":
        body += ["<h2>Where the target exists</h2>", range_section(d, t["term_id"], root),
                 "<h2>What is affected through it</h2>", target_susceptibility(d, t["term_id"], root)]
    return page(t["term"], "\n".join(body), root)


def facets_page(d):
    rows = [[f'<a href="#{f}">{label(f)}</a>', esc(FACET_QUESTIONS[f])] for f in FACETS]
    body = ['<h1>Facets</h1>', FACETS_INTRO, table(["Facet", "Question it answers"], rows),
            '<p class="meta">Terms with no entity yet are listed in grey. A term with children shows its own count and the total through the terms below it.</p>']
    for facet in FACETS:
        terms = [t for t in d["terms"].values() if t["facet"] == facet]
        roots = sorted((t for t in terms if not t.get("parent_id")),
                       key=lambda t: t["term"].lower())

        def branch(t):
            """One <li>, with its children nested below it."""
            n = len(entities_with_term(d, t["term_id"]))
            kids = term_children(d, t["term_id"])
            cls = "" if n or kids else ' class="unused"'
            count = str(n)
            if kids:
                total = len(entities_below_term(d, t["term_id"]))
                count = f"{n} / {total}" if n else str(total)
            inner = f'<ul class="terms">{"".join(branch(k) for k in kids)}</ul>' if kids else ""
            return f'<li{cls}>{term_link(t, "")} <span class="n">{count}</span>{inner}</li>'

        body.append(f'<h2 id="{facet}">{label(facet)}</h2>'
                    f'<ul class="terms">{"".join(branch(t) for t in roots)}</ul>')
    return page("Facets", "\n".join(body), "", "facets.html")


# ------------------------------------------------------------------ folds, taxa, references
def folds_page(d):
    by_fold = defaultdict(list)
    for eid, hs in d["by_entity"]["homology"].items():
        for h in hs:
            by_fold[h["fold"]].append((eid, h))
    body = ["<h1>Protein families and folds</h1><p>Each heading is a unit of documented common "
            "ancestry among the catalog's proteins: a structural fold (the RIP fold), a domain "
            "(TIR, Kunitz) or a gene family or superfamily (the conotoxin superfamilies, "
            "secreted phospholipase A2), whichever is the most specific unit the evidence "
            "supports. Under each are the entities that carry it and the domains their de novo "
            "producers sit in. Molecules that are not gene-encoded proteins or peptides, such as "
            "polyketides and alkaloids, have no entry here. A protein family or fold spanning "
            "domains on its own rows is "
            "the evidence the catalog can offer; a facet asserting it is not.</p>"]
    for fold in sorted(by_fold, key=str.lower):
        members = sorted(by_fold[fold], key=lambda p: d["names"][p[0]].lower())
        doms = sorted({x for eid, _ in members for x in made_domains(d, eid)})
        rows_html = [[entity_link(d, eid, ""), fold_links(h),
                      " ".join(domain_tag(x) for x in made_domains(d, eid))]
                     for eid, h in members]
        body.append(f'<h2 id="{slug(fold)}">{esc(fold)} <span class="n">{len(members)}</span> '
                    f'{" ".join(domain_tag(x) for x in doms)}</h2>'
                    + table(["Entity", "Accessions", "Made in"], rows_html))
    return page("Protein families and folds", "\n".join(body), "", "folds.html")


def taxon_entities(d):
    """{taxon_name: [(entity_id, provenance)]}."""
    out = defaultdict(list)
    for eid, prods in d["by_entity"]["producer"].items():
        for p in prods:
            out[p["taxon_name"]].append((eid, p["provenance"]))
    return out


def taxon_links(t):
    out = []
    if t.get("ncbi_taxid"):
        out.append(f'<a href="https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id={t["ncbi_taxid"]}">NCBI {t["ncbi_taxid"]}</a>')
    if t.get("ott_id"):
        out.append(f'<a href="https://tree.opentreeoflife.org/taxonomy/browse?id={t["ott_id"]}">OTT {t["ott_id"]}</a>')
    return " · ".join(out)


def taxon_row(d, name, entries):
    t = d["taxa"].get(name, {})
    made = [entity_link(d, e, "") for e, p in entries if p not in CARRIED]
    carried = [entity_link(d, e, "") + f' <span class="n">{esc(p.replace("_", " "))}</span>'
               for e, p in entries if p in CARRIED]
    note = ' <span class="uncited">not on a backbone</span>' if t.get("ott_broken") or t.get("ott_absent") else ""
    return [f'<i id="{slug(name)}">{esc(name)}</i>{note}', esc(t.get("rank")),
            "<br>".join(made), "<br>".join(carried), taxon_links(t)]


def taxa_page(d):
    by_taxon = taxon_entities(d)
    body = ["<h1>Producer taxa</h1><p>Grouped by domain for navigation only. "
            "<em>Makes</em> counts de novo producers; <em>carries</em> covers horizontally "
            "acquired, sequestered and symbiont-derived records, which distribution scoring "
            "excludes.</p>"]
    for dom in DOMAINS:
        names = sorted(n for n in by_taxon
                       if (d["taxa"].get(n, {}).get("domain") or producer_domain(d, n)) == dom)
        if not names:
            continue
        body.append(f"<h2>{domain_tag(dom)} {len(names)}</h2>"
                    + table(["Taxon", "Rank", "Makes", "Carries", "Links"],
                            [taxon_row(d, n, by_taxon[n]) for n in names]))
    return page("Taxa", "\n".join(body), "", "taxa.html")


def producer_domain(d, taxon_name):
    """Domain from producer rows, for taxa without a taxon-table row."""
    for prods in d["by_entity"]["producer"].values():
        for p in prods:
            if p["taxon_name"] == taxon_name and p["domain"]:
                return p["domain"]
    return None


def citing_entities(d):
    """{ref_id: set(entity_id)} across every table that cites a reference."""
    out = defaultdict(set)
    for name in ["entity_facet", "producer", "immunity", "counter_adaptation", "entity_reference"]:
        for eid, recs in d["by_entity"][name].items():
            for r in recs:
                if r.get("ref_id"):
                    out[r["ref_id"]].add(eid)
    return out


def references_page(d):
    cites = citing_entities(d)
    items = []
    for ref in sorted(d["refs"].values(), key=lambda r: (r["citation"].lower(), r["ref_id"])):
        pre = ' <span class="uncited">preprint</span>' if ref["is_preprint"] else ""
        ents = ", ".join(entity_link(d, e, "") for e in
                         sorted(cites.get(ref["ref_id"], ()), key=lambda x: d["names"][x].lower()))
        items.append(f'<li id="{esc(ref["ref_id"])}"><b>{esc(ref["citation"])}</b>{pre}. '
                     f'{esc(ref["title"])} <i>{esc(ref["journal"])}</i>. {external_ids(ref)}'
                     f'<div class="cites">{ents}</div></li>')
    body = f'<h1>References</h1><ol class="refs">{"".join(items)}</ol>'
    return page("References", body, "", "references.html")


def about_page(counts):
    stats = "".join(f"<li>{n} {k}</li>" for k, n in counts.items())
    body = f"""<h1>About</h1>
<p>toxonomy is a taxonomy of toxins, kept separate from the taxonomy of the organisms that
make them so that the two can be compared.
Source and issues: <a href="{REPO_URL}">{REPO_URL}</a>.</p>
<h2>Reading the pages</h2>
<ul>
<li><b>Uncited</b> marks a facet assignment with no reference behind it yet: a defensible
reading, not a cited finding. A cited one points to a reference already linked to the entity
whose abstract states or clearly implies the value. That is a light check: full texts were
not read, and a citation is not a validation.</li>
<li><b>Made in</b> counts only de novo producers. Organisms that acquired the genes, host a
symbiont that makes the molecule, or sequester it from the diet carry it without making it.</li>
<li><b>Distribution</b> is computed by <code>scripts/reconcile.py</code> against two species
trees that are never joined: Open Tree of Life for eukaryotes and an NCBI cladogram for
Bacteria and Archaea. Counts are lower bounds over the taxa the catalog samples. A single
recorded producer is not assessable.</li>
<li>The <code>distribution_pattern</code> facet is an assertion from the literature; the
computed distribution is what the rows support. Where they disagree, the rows win.</li>
<li><b>Susceptibility</b> is recorded in two layers. A target page says where the target
itself exists; an entity's susceptibility table says which clades that entity actually
reaches through it, which is usually narrower. A clade with no row is a clade nothing has
been recorded for, not one the entity leaves alone.</li>
</ul>
<h2>License</h2>
<p>The catalog (this website, <code>toxonomy.db</code> and <code>toxonomy.json</code>) is licensed
under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; the code is MIT.
Credit it as: toxonomy, copyright (c) 2026 jeargle, <a href="{REPO_URL}">{REPO_URL}</a>. GTDB
lineages in the catalog come from the <a href="https://gtdb.ecogenomic.org/downloads">GTDB
release files</a>, also CC BY-SA 4.0; credit GTDB where you use them.</p>
<p>Sources: GTDB (CC BY-SA 4.0), UniProt (CC BY 4.0), InterPro and Pfam (CC0), Open Tree of Life
(CC0), NCBI Taxonomy, and PubMed and Crossref bibliographic metadata (facts; citation data courtesy
of the U.S. National Library of Medicine). See the README for what comes from where.</p>
<h2>Downloads</h2>
<ul><li><a href="toxonomy.db">toxonomy.db</a> (SQLite)</li>
<li><a href="toxonomy.json">toxonomy.json</a> (every table, as row lists)</li></ul>
<h2>Contents</h2><ul>{stats}</ul>"""
    return page("About", body, "", "about.html")


# ------------------------------------------------------------------ static assets
CSS = """
:root{--fg:#1d2327;--mute:#5f6b73;--line:#dde3e7;--bg:#fff;--accent:#1f5f8b;
--bac:#d9ecf7;--arc:#f7e6cf;--euk:#dff1df;--vir:#eee}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,sans-serif;color:var(--fg);background:var(--bg)}
header{display:flex;gap:1.5rem;align-items:baseline;padding:.8rem 1.5rem;border-bottom:1px solid var(--line);flex-wrap:wrap}
.brand{font-weight:700;font-size:1.2rem;color:var(--fg);text-decoration:none}
nav a{margin-right:1rem;color:var(--mute);text-decoration:none}nav a.on,nav a:hover{color:var(--accent)}
main{max-width:1150px;margin:0 auto;padding:1rem 1.5rem 3rem}footer{color:var(--mute);font-size:.85rem;padding:1rem 1.5rem;border-top:1px solid var(--line)}
a{color:var(--accent)}h1{font-size:1.6rem;margin:.6rem 0}h2{font-size:1.15rem;margin-top:1.8rem;border-bottom:1px solid var(--line);padding-bottom:.2rem}
.lede{max-width:52rem}.meta,.aka,.n,.none{color:var(--mute)}.n{font-size:.85em}
table{border-collapse:collapse;width:100%;margin:.4rem 0;font-size:.92rem}
th,td{text-align:left;vertical-align:top;padding:.35rem .5rem;border-bottom:1px solid var(--line)}
th{font-weight:600;background:#f6f8f9;position:sticky;top:0}
.sortable th{cursor:pointer;user-select:none}.sortable th:hover{color:var(--accent)}
.dom{display:inline-block;padding:0 .4rem;border-radius:.6rem;font-size:.8rem;margin-right:.2rem}
.dom-bacteria{background:var(--bac)}.dom-archaea{background:var(--arc)}.dom-eukaryota{background:var(--euk)}.dom-virus{background:var(--vir)}
.st{display:inline-block;padding:0 .4rem;border-radius:.6rem;font-size:.8rem;white-space:nowrap}
.st-susceptible{background:#fde2e1}.st-insensitive{background:#dff0e4}.st-no_target{background:#eceff1;color:#555}
.uncited{color:#9a6b00;font-size:.85em}
.filters{display:flex;flex-wrap:wrap;gap:.6rem 1.2rem;margin:1rem 0 .3rem}
.filters label{font-size:.9rem;color:var(--mute)}.filters input,.filters select{font:inherit;padding:.2rem .3rem;max-width:16rem}
ul.terms{columns:3 16rem;padding-left:1.2rem}ul.terms li.unused a{color:var(--mute)}
ol.refs li{margin-bottom:.7rem}.cites{font-size:.85rem;color:var(--mute)}
"""

FILTER_JS = """
(function(){
  var rows=[].slice.call(document.querySelectorAll('#entities tbody tr'));
  var ctl=[].slice.call(document.querySelectorAll('[data-filter]'));
  var shown=document.getElementById('shown');
  function match(r){
    return ctl.every(function(c){
      var v=c.value.trim().toLowerCase(), k=c.dataset.filter;
      if(!v) return true;
      var have=(r.dataset[k]||'').toLowerCase();
      return k==='text' ? have.indexOf(v)>=0 : have.split('|').indexOf(v)>=0;
    });
  }
  function apply(){
    var n=0;
    rows.forEach(function(r){var ok=match(r);r.style.display=ok?'':'none';if(ok)n++;});
    shown.textContent=n+' of '+rows.length+' entities shown';
  }
  ctl.forEach(function(c){c.addEventListener('input',apply);});
  var tbody=document.querySelector('#entities tbody');
  [].slice.call(document.querySelectorAll('#entities th')).forEach(function(th,i){
    var asc=true;
    th.addEventListener('click',function(){
      rows.sort(function(a,b){
        var x=a.cells[i].textContent.toLowerCase(), y=b.cells[i].textContent.toLowerCase();
        return (x<y?-1:x>y?1:0)*(asc?1:-1);
      });
      asc=!asc; rows.forEach(function(r){tbody.appendChild(r);});
    });
  });
  apply();
})();
"""


# ------------------------------------------------------------------ build
def dump_json(conn):
    tables = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    return {t: rows(conn, f"SELECT * FROM {t}") for t in tables}


def build(db_path, out_dir):
    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    d = load(conn)
    counts = {"entities": len(d["entities"]),
              "producer records": sum(len(v) for v in d["by_entity"]["producer"].values()),
              "taxa": len(d["taxa"]), "references": len(d["refs"])}
    write(out_dir, "style.css", CSS)
    write(out_dir, "filter.js", FILTER_JS)
    write(out_dir, "index.html", index_page(d, counts))
    write(out_dir, "facets.html", facets_page(d))
    write(out_dir, "folds.html", folds_page(d))
    write(out_dir, "groups.html", groups_page(d))
    write(out_dir, "taxa.html", taxa_page(d))
    write(out_dir, "references.html", references_page(d))
    write(out_dir, "about.html", about_page(counts))
    for e in d["entities"]:
        write(out_dir, f"entity/{e['entity_id']}.html", entity_page(d, e))
    for t in d["terms"].values():
        write(out_dir, f"term/{t['term_id']}.html", term_page(d, t))
    write(out_dir, "toxonomy.json", json.dumps(dump_json(conn), indent=1))
    conn.close()
    shutil.copyfile(db_path, out_dir / "toxonomy.db")
    return sum(1 for _ in out_dir.rglob("*.html"))


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "toxonomy.db")
    out = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "_site")
    print(f"wrote {build(db, out)} pages to {out}")
