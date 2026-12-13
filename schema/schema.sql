-- toxonomy: a catalog of biological molecules that attack other biological systems,
-- traced to their de novo producers. Producer lineage is recorded on every producer row
-- and compared against the species tree, but is never a classification axis.
-- SQLite dialect; portable to Postgres by swapping INTEGER PRIMARY KEY for SERIAL/IDENTITY.

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------- references
CREATE TABLE reference (
    ref_id      TEXT PRIMARY KEY,          -- short key, e.g. 'gucinski2019'
    citation    TEXT NOT NULL,             -- 'Gucinski et al. 2019'
    title       TEXT,
    year        INTEGER,
    journal     TEXT,
    doi         TEXT,
    pmid        TEXT,
    is_preprint INTEGER NOT NULL DEFAULT 0 CHECK (is_preprint IN (0,1))
);

-- ------------------------------------------------------------------ entities
-- Three unit types that do not merge cleanly into one row shape:
--   gene_family  a toxin gene family, protein or small RNA (the molecule is an instance)
--   bgc          a biosynthetic gene cluster (the molecule is its product)
--   compound     a small molecule whose producing genes are unknown or in another taxon
CREATE TABLE entity (
    entity_id   TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    unit_type   TEXT NOT NULL CHECK (unit_type IN ('gene_family','bgc','compound')),
    aka         TEXT,
    description TEXT
);

-- ------------------------------------------------------- controlled vocabulary
-- One table for every facet. external_id points at GO / ChEBI / InterPro / SO
-- where a public term exists; local terms are minted only where none does.
CREATE TABLE cv_term (
    term_id         TEXT PRIMARY KEY,
    facet           TEXT NOT NULL CHECK (facet IN (
                        'chemical_nature','molecular_target','mode_of_action',
                        'delivery','self_protection','antagonist_relation',
                        'mobility_context','distribution_pattern')),
    term            TEXT NOT NULL,
    definition      TEXT,
    -- Optional parent term, within the same facet. The vocabulary is a forest: a term
    -- may have one parent and any number of children, and a parent is an ordinary term
    -- that an entity may also be assigned to when the finer site is unknown. It exists
    -- so that sibling terms roll up: six ribosome sites, five of them with one entity
    -- each, are one target when asked that way.
    -- Deferred: the table references itself, so a child may be loaded before its
    -- parent; the constraint is checked once, at commit.
    parent_id       TEXT REFERENCES cv_term(term_id) DEFERRABLE INITIALLY DEFERRED,
    external_id     TEXT,
    external_source TEXT CHECK (external_source IN ('GO','ChEBI','InterPro','SO','local')),
    UNIQUE (facet, term)
);

CREATE TABLE entity_facet (
    entity_id TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    term_id   TEXT NOT NULL REFERENCES cv_term(term_id),
    ref_id    TEXT REFERENCES reference(ref_id),
    PRIMARY KEY (entity_id, term_id)
);

-- --------------------------------------------------------------------- taxa
-- The species-tree backbone's node table. gtdb_lineage is nullable: the GTDB
-- API was unreachable at build time and scripts/build_tree.py fills it when up.
-- ott_broken marks taxa that are NOT nodes in the Open Tree synthetic tree
-- (e.g. Escherichia coli, paraphyletic with Shigella) and so cannot be placed
-- on the Open Tree backbone at all.
CREATE TABLE taxon (
    ncbi_taxid      INTEGER PRIMARY KEY,
    scientific_name TEXT NOT NULL UNIQUE,
    rank            TEXT,
    domain          TEXT CHECK (domain IN ('Bacteria','Archaea','Eukaryota','Virus')),
    ncbi_lineage    TEXT,
    gtdb_lineage    TEXT,
    ott_id          INTEGER,
    ott_broken      INTEGER NOT NULL DEFAULT 0 CHECK (ott_broken IN (0,1)),
    -- ott_absent: not present in the Open Tree synthetic tree at all (vs
    -- ott_broken, which is present but not as a node of its own).
    ott_absent      INTEGER NOT NULL DEFAULT 0 CHECK (ott_absent IN (0,1))
);

-- ------------------------------------------------------------------ producers
-- Many producers per entity. provenance separates making it from carrying it.
CREATE TABLE producer (
    producer_id  INTEGER PRIMARY KEY,
    entity_id    TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    taxon_name   TEXT NOT NULL,
    ncbi_taxid   INTEGER REFERENCES taxon(ncbi_taxid),
    domain       TEXT CHECK (domain IN ('Bacteria','Archaea','Eukaryota','Virus')),
    lineage_note TEXT,
    provenance   TEXT NOT NULL CHECK (provenance IN
                     ('de_novo','sequestered','symbiont_derived','horizontally_acquired','ambiguous')),
    ref_id       TEXT REFERENCES reference(ref_id)
);

-- ------------------------------------------------------------------- homology
CREATE TABLE homology (
    homology_id  INTEGER PRIMARY KEY,
    entity_id    TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    fold         TEXT NOT NULL,
    interpro_acc TEXT,
    pfam_acc     TEXT,
    note         TEXT
);

-- -------------------------------------------------------------------- immunity
-- Recorded separately from self_protection facet so that the FOLD of the
-- immunity protein can be compared against the FOLD of the toxin. Unrelated
-- immunity folds flanking similar toxin folds is the convergence test.
CREATE TABLE immunity (
    immunity_id   INTEGER PRIMARY KEY,
    entity_id     TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    immunity_name TEXT,
    immunity_fold TEXT,
    mechanism     TEXT CHECK (mechanism IN
                      ('immunity_protein','target_modification','target_replacement',
                       'drug_modification','ribosomal_protection','repair','efflux',
                       'sequestration','none_required','unknown')),
    ref_id        TEXT REFERENCES reference(ref_id)
);

-- ----------------------------------------------------------- counter-adaptation
-- The other half of every arms race: what the target lineage evolved in reply.
CREATE TABLE counter_adaptation (
    ca_id      INTEGER PRIMARY KEY,
    entity_id  TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    taxon_name TEXT NOT NULL,
    mechanism  TEXT CHECK (mechanism IN
                   ('target_site_substitution','target_modification','repair',
                    'binding_protein','metabolic_detox','sequestration','surveillance_response',
                    'evasion_of_recognition','behavioural','unknown')),
    note       TEXT,
    ref_id     TEXT REFERENCES reference(ref_id)
);

-- ------------------------------------------------- target provenance (two layers)
-- Clades used by the target layers. Kept apart from `taxon`, which holds producer
-- organisms and feeds distribution scoring: these are mostly high-rank clades and
-- must not be counted as sampled producer taxa. `ncbi_lineage` is the ancestor path
-- excluding the clade itself, so a common ancestor is a shared lineage prefix.
CREATE TABLE clade (
    ncbi_taxid      INTEGER PRIMARY KEY,
    scientific_name TEXT NOT NULL UNIQUE,
    rank            TEXT,
    ncbi_lineage    TEXT
);

-- Layer 1: where the target itself exists, keyed on the vocabulary term, so one
-- fill serves every entity that attacks that target. `absent` rows record a
-- documented loss or exception inside an otherwise covered clade.
CREATE TABLE target_range (
    tr_id      INTEGER PRIMARY KEY,
    term_id    TEXT NOT NULL REFERENCES cv_term(term_id) ON DELETE CASCADE,
    ncbi_taxid INTEGER NOT NULL REFERENCES clade(ncbi_taxid),
    presence   TEXT NOT NULL CHECK (presence IN ('present','absent')),
    note       TEXT,
    ref_id     TEXT REFERENCES reference(ref_id),
    UNIQUE (term_id, ncbi_taxid)
);

-- Layer 2: which clades one entity actually affects through one target. A target
-- can be present and the toxin still inactive, so this is recorded per entity and
-- per target, never inherited from layer 1.
--   susceptible  demonstrated or well-supported effect
--   insensitive  target present, this entity does not act on it
--   no_target    clade lacks the target altogether
-- `evidence` says what kind of observation stands behind the row, from a purified
-- target assay down to an inference from sequence.
CREATE TABLE susceptibility (
    sus_id     INTEGER PRIMARY KEY,
    entity_id  TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    term_id    TEXT NOT NULL REFERENCES cv_term(term_id),
    ncbi_taxid INTEGER NOT NULL REFERENCES clade(ncbi_taxid),
    status     TEXT NOT NULL CHECK (status IN ('susceptible','insensitive','no_target')),
    evidence   TEXT NOT NULL CHECK (evidence IN
                   ('purified_target','cell_or_organism','observational','sequence_inference')),
    note       TEXT,
    ref_id     TEXT REFERENCES reference(ref_id),
    UNIQUE (entity_id, term_id, ncbi_taxid)
);

CREATE TABLE entity_reference (
    entity_id TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    ref_id    TEXT NOT NULL REFERENCES reference(ref_id),
    role      TEXT CHECK (role IN ('primary','mechanism','evolution','review')),
    PRIMARY KEY (entity_id, ref_id, role)
);

-- ------------------------------------------------------------------- groups
-- A group is a named, curated list of entities: a chemical family such as the
-- cardenolides, or a producer group such as cone-snail venom peptides. It carries no
-- facets, producers or required citations, so a loose grouping cannot be read as a
-- claim of common descent. The entity stays the unit of evidence.
CREATE TABLE entity_group (
    group_id    TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    kind        TEXT NOT NULL CHECK (kind IN ('chemical_family','producer_group','protein_family','convergence_group')),
    scope       TEXT,
    description TEXT NOT NULL,
    basis       TEXT NOT NULL
);

CREATE TABLE entity_group_member (
    group_id  TEXT NOT NULL REFERENCES entity_group(group_id) ON DELETE CASCADE,
    entity_id TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    note      TEXT,
    PRIMARY KEY (group_id, entity_id)
);

-- --------------------------------------------------------- biosynthetic genes
-- The small-molecule counterpart of homology: which enzyme a producer uses at which
-- pathway step. Keyed on the producer because convergence lives there: two producers of
-- one compound can reach it through different enzyme families. enzyme_family and
-- pathway_step are curated labels that act as join keys, as homology.fold does.
CREATE TABLE biosynthetic_gene (
    entity_id     TEXT NOT NULL REFERENCES entity(entity_id) ON DELETE CASCADE,
    ncbi_taxid    INTEGER NOT NULL REFERENCES taxon(ncbi_taxid),
    gene          TEXT NOT NULL,
    enzyme_family TEXT NOT NULL,
    pathway_step  TEXT NOT NULL,
    evidence      TEXT NOT NULL CHECK (evidence IN
                      ('heterologous_or_in_vitro','knockdown_or_knockout',
                       'expression_correlation','sequence_inference')),
    note          TEXT,
    ref_id        TEXT REFERENCES reference(ref_id),
    UNIQUE (entity_id, ncbi_taxid, gene, pathway_step)
);

CREATE INDEX idx_taxon_domain     ON taxon(domain);
CREATE INDEX idx_producer_entity  ON producer(entity_id);
CREATE INDEX idx_producer_domain  ON producer(domain);
CREATE INDEX idx_facet_term       ON entity_facet(term_id);
CREATE INDEX idx_homology_fold    ON homology(fold);
CREATE INDEX idx_immunity_fold    ON immunity(immunity_fold);
CREATE INDEX idx_target_range_term ON target_range(term_id);
CREATE INDEX idx_suscept_entity    ON susceptibility(entity_id);
CREATE INDEX idx_suscept_term      ON susceptibility(term_id);
CREATE INDEX idx_group_member_entity ON entity_group_member(entity_id);
CREATE INDEX idx_gene_entity       ON biosynthetic_gene(entity_id);

-- --------------------------------------------------------------------- views
-- Insensitive clades with no counter-adaptation mechanism recorded: leads for the
-- counter_adaptation table, not findings.
CREATE VIEW v_insensitivity_leads AS
SELECT s.entity_id, t.term AS target, c.scientific_name AS clade,
       s.evidence, s.note, s.ref_id
FROM susceptibility s
JOIN cv_term t ON t.term_id = s.term_id
JOIN clade c   ON c.ncbi_taxid = s.ncbi_taxid
WHERE s.status = 'insensitive'
  AND NOT EXISTS (SELECT 1 FROM counter_adaptation ca
                  WHERE ca.entity_id = s.entity_id
                    AND ca.taxon_name = c.scientific_name);

-- Entities whose target is present in a clade they do not reach, next to the
-- entities that do reach it: the convergence question asked target-side.
CREATE VIEW v_susceptibility_gap AS
SELECT t.term AS target, c.scientific_name AS clade,
       GROUP_CONCAT(CASE WHEN s.status = 'susceptible'  THEN s.entity_id END, '; ') AS affected,
       GROUP_CONCAT(CASE WHEN s.status = 'insensitive'  THEN s.entity_id END, '; ') AS unaffected
FROM susceptibility s
JOIN cv_term t ON t.term_id = s.term_id
JOIN clade c   ON c.ncbi_taxid = s.ncbi_taxid
GROUP BY s.term_id, s.ncbi_taxid
HAVING affected IS NOT NULL AND unaffected IS NOT NULL;

-- Wide view: one row per entity with its facet values pivoted into columns.
CREATE VIEW v_entity_facets AS
SELECT e.entity_id, e.name, e.unit_type,
       GROUP_CONCAT(CASE WHEN c.facet='molecular_target'    THEN c.term END, '; ') AS targets,
       GROUP_CONCAT(CASE WHEN c.facet='mode_of_action'      THEN c.term END, '; ') AS modes,
       GROUP_CONCAT(CASE WHEN c.facet='chemical_nature'     THEN c.term END, '; ') AS chemistry,
       GROUP_CONCAT(CASE WHEN c.facet='delivery'            THEN c.term END, '; ') AS delivery,
       GROUP_CONCAT(CASE WHEN c.facet='self_protection'     THEN c.term END, '; ') AS self_protection,
       GROUP_CONCAT(CASE WHEN c.facet='antagonist_relation' THEN c.term END, '; ') AS antagonists
FROM entity e
LEFT JOIN entity_facet ef ON ef.entity_id = e.entity_id
LEFT JOIN cv_term c       ON c.term_id    = ef.term_id
GROUP BY e.entity_id;

-- Convergence candidates: entity pairs sharing a molecular target but NO fold in common.
-- An entity can carry several fold rows (one per domain), so "no shared fold" is tested
-- across all of them, not row by row. One output row per (target, pair).
CREATE VIEW v_target_convergence AS
SELECT t.term AS target, a.entity_id AS entity_a, b.entity_id AS entity_b,
       (SELECT GROUP_CONCAT(fold, '; ') FROM homology WHERE entity_id = a.entity_id) AS folds_a,
       (SELECT GROUP_CONCAT(fold, '; ') FROM homology WHERE entity_id = b.entity_id) AS folds_b
FROM entity_facet fa
JOIN cv_term t       ON t.term_id = fa.term_id AND t.facet = 'molecular_target'
JOIN entity_facet fb ON fb.term_id = fa.term_id AND fb.entity_id > fa.entity_id
JOIN entity a        ON a.entity_id = fa.entity_id
JOIN entity b        ON b.entity_id = fb.entity_id
WHERE EXISTS (SELECT 1 FROM homology WHERE entity_id = a.entity_id)
  AND EXISTS (SELECT 1 FROM homology WHERE entity_id = b.entity_id)
  AND NOT EXISTS (SELECT 1 FROM homology ha JOIN homology hb ON hb.fold = ha.fold
                  WHERE ha.entity_id = a.entity_id AND hb.entity_id = b.entity_id);

-- Enzyme family used at each pathway step, member by member, inside each group.
CREATE VIEW v_group_steps AS
SELECT m.group_id, b.pathway_step, b.entity_id, b.enzyme_family,
       GROUP_CONCAT(DISTINCT t.scientific_name) AS producers
FROM entity_group_member m
JOIN biosynthetic_gene b ON b.entity_id = m.entity_id
JOIN taxon t             ON t.ncbi_taxid = b.ncbi_taxid
GROUP BY m.group_id, b.pathway_step, b.entity_id, b.enzyme_family;

-- Steps at which the members of a group use different enzyme families: where the
-- group's members reach one product by different routes.
CREATE VIEW v_step_divergence AS
SELECT group_id, pathway_step, COUNT(DISTINCT enzyme_family) AS n_families,
       GROUP_CONCAT(DISTINCT enzyme_family) AS families
FROM v_group_steps
GROUP BY group_id, pathway_step
HAVING COUNT(DISTINCT enzyme_family) > 1;
