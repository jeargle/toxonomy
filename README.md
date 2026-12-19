# toxonomy

A catalog of biological molecules that attack other biological systems — protein toxins,
specialized metabolites including antibiotics, and the defense systems that deploy them —
traced to the organisms that actually make them.

Each molecule is classified by what it is, what it attacks, how it acts and how its
producer survives it. Producers are recorded separately, each marked as a de novo producer
or as a carrier that sequesters the molecule from its diet, hosts a symbiont that makes it,
or acquired the genes horizontally. Tetrodotoxin is the standard cautionary case: it is
best known from pufferfish and newts, but here the pufferfish accumulates it from its diet,
the newt's comes from symbionts, and the de novo producer recorded is a skin-symbiont
*Pseudomonas*. Each molecule's distribution on the species tree is then computed from those
rows (`scripts/reconcile.py`), not assumed.

The producer's lineage is deliberately not a classification axis. In phylogenetic terms a
toxin is a character to be mapped onto the species tree; grouping toxins by the taxa that
carry them would presuppose the answer to the question the catalog is built to ask —
whether a molecule's history follows its producers' history or cuts across it by
horizontal transfer, symbiosis or convergence.

## Status

Schema plus a seed catalog covering two rounds, then a producer round. The first round took one thread —
molecules that attack the translation apparatus. The second widened it across the facet
space: membrane and cell-wall attack, ion channels, the cytoskeleton, DNA, the NAD+
pool, small-molecule chemistry, and the first archaeal entries. The producer round added
verified producers to the antibiotic and pore-forming entities; the other groups still
have one recorded producer each.

102 entities, 195 producer records over 160 taxa (62 Bacteria, 93 Eukaryota, 5 Archaea),
72 protein family or fold assignments (47 with an InterPro accession), 29 self-protection records, 23
counter-adaptations, 129 vocabulary terms of which 128 are in use, 13 of them parents of 36 finer terms, 776 facet assignments,
313 references, 32 biosynthetic-gene rows and 24 entity groups. Target provenance covers 42 of the 43 finest-grained target terms with 50 range rows,
and 113 susceptibility rows over 79 entities and 83 of the 109 entity-target pairs, against 48 clades. 53 of the 66 bacterial and archaeal taxa carry a GTDB lineage (see Build).
The newest addition is the omega-atracotoxins, from venoms already in the catalog, and it sharpens the
catalog's oldest unanswered question. They are 37-residue inhibitor cystine knots that block insect calcium
channels, both mid-low- and high-voltage-activated, reversibly and without touching the voltage dependence
of activation, which makes them pore blockers rather than gating modifiers — the opposite mode from the
delta-atracotoxins of the same venom, which modify gating at the sodium channel. Those two are relatives,
since the spider knottins descend from one ancestral scaffold, so this is divergence within a radiation
rather than a second invention. The sharp part is across phyla. `mt.cav` now carries two knot-bearing
lineages with opposite phyletic preferences, these blocking insect channels and not mammalian ones while the
assassin bug Ptu1 peptides block the vertebrate N-type channel, and alongside them the cone snail
omega-conotoxins, whose scaffold the original structure paper called structurally homologous to this one
despite limited sequence identity. Three knots, one channel family, no study that tests them against each
other. The entity also carries the catalog's newest `insensitive` susceptibility row, for mammalian calcium
channels, with scanning mutagenesis placing that selectivity in a small surface epitope rather than in the
scaffold. Scope is the omega-ACTX-1 family; the omega-ACTX-2 family of the same venoms blocks the same
channels and is reported to share no homology with it, so it is the next trigger.
Before it came the sea anemone sodium-channel toxins, which completed something. `nav_site3_gating`
held two lineages that had found neurotoxin receptor site 3 from unrelated folds; it now holds three, with
cnidarians joining the scorpions and the spiders. The anemone peptides are 46 to 49 residues on three
disulfides, fired from nematocysts to paralyse prey, and types 1 and 2 are one entity because they are one
family: the same disulfide bridges in the same places, ten fully conserved residues including the six
cysteines, and a common ancestral gene proposed for both. Writing the group up properly also meant weakening
its central phrase. "The same site" turns out to be the convenient wording rather than the measured one:
competition on rat brain synaptosomes runs one way only, the anemone toxin displacing bound scorpion toxin
while the scorpion toxin does not displace it, which the authors of that 1980 experiment took as evidence
the two bind differently. Three lineages overlapping on one small extracellular loop, then, not three
lineages occupying it identically. This is also the catalog's first cnidarian toxin and its first delivery
by nematocyst, a route `dl.injected` has named in its definition since the beginning with nothing to put in
it. Sea anemone type 3 toxins reach the same site from a fourth, unrelated structure, and are the trigger
for coming back.
Before it came the solenopsins, the hundredth entity, and the first alkaloid here made by an
arthropod: the other nine come from plants, bacteria, a dinoflagellate or vertebrates. They are most of
what is in a fire ant sting, 2-methyl-6-alkylpiperidines differing by side-chain length, with a profile
particular to each species. Two things about them are worth the entry, and both are
about how little is settled. The one recorded target is a signal rather than a structure: solenopsin A
disrupts quorum sensing in Pseudomonas aeruginosa, with C4-homoserine lactone restoring signalling and
3-oxo-C12 not, which puts the action on the rhl circuit. `mt.quorum_sensing` is a new term for an axis the
catalog has never had, interfering with a message instead of attacking a target. It is recorded with
reservations written into the entity: the proposed mimicry rests on solenopsin A resembling 3-oxo-C12, which
is the las signal, while the rescue implicates rhl, so structure and function point at different circuits
and no mode of action is recorded; the study is drug discovery in a human opportunistic pathogen rather than
anything a fire ant meets; and unrelated long-chain amphiphiles, human steroids among them, inhibit
acyl-homoserine-lactone signalling at high concentrations, so shape alone proves little. The second thing is
an absence recorded on purpose:
the alkaloids kill bacteria outright and potently, 2 micrograms per millilitre against Staphylococcus
aureus for solenopsin B, but no molecular target is given for that, because the obvious one was tested and
failed, solenopsins not lowering surface tension or changing surface hydrophobicity the way a detergent
would. The biosynthesis rests on a single paper proposing an acetate route by analogy with coniine, so this
is a second cantharidin: a committed step nobody has identified.
Before it came mastoparan, which turned an assumption in this catalog into a measurement. The
pore_formers group has always rested on folds looking unrelated; for one pair that has now been tested.
Microsynteny across aculeate genomes places melittin and the wasp mastoparans in different genomic regions,
and melittin is restricted to bees, single-copy in a conserved region across Apis, Osmia, Ceratina and
Bombus. They are not homologous. Yet in protein-embedding space melittin sits closest to the mastoparans,
which the authors of that analysis read as functional convergence: a bee and a wasp arriving at the same
short amphipathic helix from different genes. Mastoparan also does something no entity here could previously
express, activating heterotrimeric G proteins directly, preferentially Go and Gi, as though it were the
intracellular face of an activated receptor; `mt.g_protein` and `ma.gprotein_activation` are new for it.
Before it, cassava and chaya joined `cyanogenic_glucoside_plant`, taking it to four
producers across three plant families. Cassava matters out of proportion to its size, because RNA interference
against CYP79D1 and CYP79D2 cut leaf glucosides to under 1 per cent of wild type, giving the entity a second
committed-step row from functional evidence. The same CYP79 family performs the same N-hydroxylation in
Euphorbiaceae as cytochrome P450TYR does in Poaceae, on a different amino acid, so the decision to keep this
entity whole now rests on two measurements rather than one and an assumption. Chaya is the opposite case and
is recorded as such: leaf cyanide content and nothing else, with its glucoside taken to be linamarin only by
inference from its relatives, and with a hundredfold disagreement between its two published quantities noted
in the producer row rather than resolved.
Before it came the papain-family proteases, the first entity in a while to come out whole
rather than split. Papaya and figs hold the enzyme in latex, pineapple carries bromelain in stem and fruit
tissue, and maize accumulates Mir1-CP at the feeding site only when something starts eating it, but MEROPS
places all of their enzymes in family C1 of clan CA with papain as the type peptidase, so the split criterion
that separated the phospholipases and the cyanogenic routes keeps these together. The defensive evidence is
the best in the catalog: papaya leaves are toxic to caterpillars, washing the latex off removes the toxicity,
painting the leaves with the cysteine-protease inhibitor E-64 removes it too, and purified papain, ficin and
bromelain are each toxic alone. What they attack is a structure rather than a molecule, the peritrophic matrix
lining the insect midgut, which `mt.peritrophic_matrix` and `ma.protease` are new terms for. And at least one
caterpillar has answered back: Trichoplusia ni carries protease-inhibiting activity in its midgut fluid that
protects its own peritrophic membrane, recorded as the catalog's twenty-third counter-adaptation.
Before it came the assassin bugs, where what is interesting is as much what was left out
as what went in. Reduviids keep two secretory glands behind one set of mouthparts: electrostimulation draws
venom from the posterior gland, harassment draws a different secretion from the anterior one, and the two
barely share a transcript. The posterior venom paralyses and kills crickets and is haemolytic, antibacterial
and cytotoxic; the anterior material does nothing in any assay anyone has run, and both papers say its
defensive role is inferred rather than tested. So only posterior families are entities here: `redulysin`, a
trialysin-family pore-former that gives `pore_formers` a seventh fold, and `ptu1_ick`, whose founding member
blocks N-type calcium channels with lower affinity than the omega-conotoxin already in the catalog. That
second one is the catalog's second inhibitor cystine knot after the spider atracotoxins, and the two fold
rows deliberately assert nothing about shared descent, because no study tests spider, assassin bug and cone
snail knots against one another. The new `reduviid_venom` group is where the two-gland arrangement and its
missing evidence are recorded.
Before it came cyanogenesis, three entities at once, which gave the catalog a strategy it
could only gesture at before. Plants, burnet moths and polydesmid millipedes all defend themselves by
releasing hydrogen cyanide from a stored precursor, and all three reach the committed step with a cytochrome
P450 from a different clan: CYP79 of the CYP71 clan in plants, CYP405A2 and CYP332A3 of the CYP4 and CYP3
clades in the moth, CYP3201B1 of the CYP2 clan in the millipede. The moth makes the same two glucosides from
the same two amino acids as its own food plant with enzymes unrelated to the plant's, which its authors call
the first biochemically identical pathway to evolve twice in different kingdoms. The millipede is stranger
again: it skips glucosylation and stores the bare cyanohydrin, and its releasing enzyme is not a lyase fold
but a lipocalin, a carrier protein, solved with cyanide bound. Two new groups record this. `cyanogenesis`
holds the three; `binary_defences` holds them beside `mustard_oil_bomb` as defences kept in two parts until
something bites, and its basis is deliberately candid that the membership is mixed, since the glucosinolate
and cyanogenic glucoside pathways both enter through CYP79 and so are relatives, while the two arthropods
are independent inventions. That group is the reason to have built this: the strategy is only visible when
the related and the independent cases sit together.
Before it came cantharidin, the blister beetles' toxin, here as a boundary the catalog
cannot draw. Meloidae make it and Oedemeridae carry it, which looks like a split candidate until you ask
what the committed step is: labelling puts fifteen-carbon farnesol into the ten-carbon product, five
carbons go missing, and the route that would account for them is openly a hypothesis. Every gene with
functional evidence sits in the mevalonate or juvenile-hormone pathway that every insect has, and for
Oedemeridae there is no pathway data at all. So the entity is kept whole not because the two families are
known to share a route but because the test cannot be put, and `docs/analysis.md` gains a fourth kind of
failure: not an answer the catalog can't reach or read, but one that does not exist anywhere and that no
tree it could build would supply. Its target is new as well, protein phosphatase 2A under a new
`mt.ser_thr_phosphatase` parent, and the self-protection row is a negative: the producing beetle's own
phosphatases are inhibited about as strongly as a mammal's, so whatever keeps it alive is not an
insensitive target.
Before it came the pederin family, the first entity here whose producer is not the
animal it is named for. Pederin is made by an uncultured Pseudomonas-like endosymbiont of Paederus
rove beetles, which carry it in the haemolymph and pass it on through the female line; the sponge
Theonella swinhoei carries the related onnamides and theopederins, made by Candidatus Entotheonella.
The two bacterial clusters correspond gene for gene in 9 of 10 at roughly 64 to 81 per cent protein
identity, which by the rule used elsewhere here keeps them one entity, yet they sit in bacteria from
different phyla, on land and in the sea. That is the horizontal transfer the ped symbiosis island was
proposed to explain, and it is why the entity carries `mb.ice` and `dp.patchy` rather than the
lineage-restricted label most single-origin entities get. Its target is new to the catalog too: the
compound binds the ribosomal E site, taking the place of the exiting tRNA's CCA end, so `mt.ribosome`
gains a seventh child, `mt.esite`. It is also the first small molecule here with an arthropod anywhere
in its producer rows, though as a carrier rather than a maker, which is the same arrangement as
tetrodotoxin and its newt.
Before it came the delta-atracotoxins of the Australian funnel-web spiders, the catalog's
first inhibitor cystine knot and its first spider. They are one entity rather than two, which is
the opposite of the scorpion case: a phylogeny of 101 spider disulfide-rich peptide superfamilies
places all of them on a single ancestral knot in the common ancestor of the Araneomorphae and the
Mygalomorphae, so the spider toxins are one recruitment that has been diversifying for about 375
million years. They bind the same receptor site 3 on the voltage-gated sodium channel as the
scorpion alpha-toxins, with the same effect on inactivation, from a fold that has nothing in
common with theirs, and the new `nav_site3_gating` group records that convergence. What the
spider phylogeny does not test is whether the spider knot is homologous to the knots of scorpions
and cone snails, which is exactly the kind of question `docs/analysis.md` argues the catalog will
have to settle for itself.
Before it came melittin, the honeybee's most abundant venom peptide, which gives the
pore-former group a sixth fold: an alpha helix with no disulfides that bends the bilayer into a
toroidal pore, beside the beta-barrels, the gasdermin and the lantibiotic. It and the bee's
phospholipase A2 are the first two entities drawn from one animal's venom, and they act together.
Before them came the scorpion channel toxins, two entities rather than one: the
sodium- and potassium-channel families share the cysteine-stabilised alpha/beta scaffold but a
phylogeny of those toxins alone recovers them as independent origins. Their mammal-active
members are dated to a window overlapping the diversification of the shrews, bats, rodents and
mongooses that eat scorpions. `mt.nav` now collects ten entities, from cnidarians, molluscs, arthropods, vertebrates, a dinoflagellate, a bacterium and a plant.
Before them came the honeybee venom phospholipase A2, the catalog's first arthropod venom
and its fourth independent recruitment of a secreted PLA2 into venom: group III, whose endogenous
relative is the mammalian group III enzyme, beside two snake events and the cone snails' group IX.
Before it came caffeine and puromycin. Caffeine is a group of two entities from the
start rather than one entity to be split later: it has evolved independently at least six times
in the flowering plants, and coffee reaches it from xanthosine with XMT-type methyltransferases
while yerba mate reaches it from xanthine with CS-type ones. Puromycin counterfeits the
aminoacyl end of a charged tRNA, so the ribosome joins it to the nascent chain and the chain is
released unfinished; it is the first entry to use the new `substrate mimicry and chain
termination` mode of action.
Before them came a structural change. Vocabulary terms may now name a parent term of the same
facet, so each facet is a forest rather than a flat list: the six ribosome sites, five of
them held by one entity each, roll up into `ribosome` without coarsening the terms the
evidence supports (see `docs/facets.md`). Before that, the single cardenolide entity, which lumped milkweed and
foxglove under one name, is now four entities split by the enzyme that makes the first
committed step, and the new *groups* hold such families together without asserting common
descent (see `docs/groups.md`). Before that came the ionophores, which carry an ion across the bilayer instead of
binding a protein: valinomycin, whose ester carbonyls enclose a dehydrated K+ ion and
shield its charge from the membrane interior; the fungal cyclohexadepsipeptides
beauvericin and the enniatins, both made by one iterative synthetase; and the
modular-polyketide polyethers monensin, nigericin and salinomycin. They are the first
entries whose target is a `transmembrane ion gradient` rather than a molecule, and the
first to use the `ionophore` mode of action. With them came the taxine alkaloids of yew,
which inhibit the sodium and calcium currents of cardiac myocytes. Before them came cinnamycin/duramycin, a natural lantibiotic that binds the
phosphatidylethanolamine head group; natamycin, a polyene macrolide that binds
ergosterol in fungal membranes; and two RNA effectors, the first entries with a
`nucleic acid` chemical nature or a messenger-RNA target: pathogen small RNAs that
hijack the host's Argonaute 1, and *Cuscuta campestris* microRNAs that cleave host mRNAs;
capsaicin, an irritant that activates the TRPV1 pain channel of mammals and so deters
them, while birds are insensitive; and the glucosinolate-myrosinase "mustard oil bomb" of
the Brassicaceae, a two-component defence whose isothiocyanates activate the TRPA1
channel and which three specialist insects are recorded as defeating; and nine conotoxin
superfamilies, which replaced the single conotoxin entity and add nicotinic, calcium-channel,
potassium-channel, NMDA, AMPA, 5-HT3, norepinephrine-transporter and somatostatin-receptor
targets. Four more cone-snail groups (conkunitzins, conodipines, contulakins and
conopressins) look recruited from other protein families. Apart from the phospholipid
target of the conodipines, no earlier entity covered any of these targets, and none had a
nucleic acid chemical nature.

## Layout

    pyproject.toml         dependencies (uv); uv.lock pins them
    LICENSE                MIT, for the code (scripts/, schema/)
    LICENSE-DATA           CC BY-SA 4.0, for the catalog (data/, docs/, the website)
    schema/schema.sql      DDL (SQLite; portable to Postgres)
    docs/facets.md         the eight facets, and the axes deliberately excluded
    docs/backbone.md       the species-tree backbone and why it is two trees
    docs/targets.md        the two target-provenance layers: range and susceptibility
    docs/groups.md         entity groups, and biosynthetic genes as the evidence for entity boundaries
    docs/analysis.md       why the catalog will need its own analysis pipelines
    docs/candidates.md     entities worth building but not built, and the triggers recorded in the data
    data/*.csv             the catalog, one CSV per table — edit these, not the DB
    data/tree_*.nwk        the backbone: tree_eukaryota.nwk and tree_bacteria_archaea.nwk
    data/gtdb_release.txt  the GTDB release the lineages in taxon.csv came from
    scripts/build_db.py    rebuild toxonomy.db from schema + data
    scripts/build_tree.py  refetch taxonomy and rebuild the backbone
    scripts/lookup_taxids.py  resolve scientific names to NCBI taxids for new producer rows
    scripts/fill_gtdb.py   fill taxon.gtdb_lineage from GTDB's release files
    scripts/reconcile.py   score each entity's distribution against the backbone
    scripts/build_site.py  render the database as a static website (_site/)
    scripts/check.py       integrity checks beyond what the foreign keys catch
    scripts/queries.sql    the queries the scheme exists to answer

## Build

Dependencies are managed with [uv](https://docs.astral.sh/uv/):

    uv sync
    uv run python scripts/build_db.py toxonomy.db   # schema + data -> toxonomy.db
    uv run python scripts/check.py                  # catalog integrity
    uv run python scripts/reconcile.py              # distribution scores
    uv run python scripts/build_site.py             # toxonomy.db -> _site/

`build_db.py` rebuilds from scratch each time; the CSVs are the source of truth and the
database is derived, so it never needs migrating during schema development.

`scripts/build_tree.py` refetches the backbone from NCBI and Open Tree. Run it by hand
when the taxon set changes and commit the regenerated `taxon.csv` and `tree_*.nwk`; it is
deliberately kept out of CI so pushes do not hit those services. It carries forward any
GTDB lineages already in `taxon.csv`.

`scripts/fill_gtdb.py` fills `taxon.gtdb_lineage` from GTDB's published release tables
(`bac120_taxonomy.tsv.gz`, `ar53_taxonomy.tsv.gz`, about 10 MB), not from its API. It
downloads them once per release, checks them against the release's MD5SUM, caches them
under `~/.cache/toxonomy/gtdb/`, and records the release in `data/gtdb_release.txt`. It
writes only unambiguous matches, because GTDB renames and splits taxa (`Bacillus` is 40
GTDB genera; *Clostridium perfringens* is listed under *Sarcina* there). Taxa it cannot
match stay null and are listed with the reason. Rerun it after `build_tree.py` when the
taxon set changes, and commit `taxon.csv` and `gtdb_release.txt`.

### Public API etiquette

NCBI, Open Tree and GTDB are free, shared services, and the scripts treat them that way.
`build_tree.py` identifies itself with a User-Agent and batches its NCBI request.
`fill_gtdb.py` takes a handful of requests per GTDB release instead of one per taxon,
spaces them a second apart, and reuses its cache. GTDB's API was unreachable when this was
built, which is one reason the release files are used. Any new script that calls a public
API should do the same: batch where the API allows, cache what is already held, keep it
out of CI, and stop when told to.

## Website

Browse the catalog at <https://jeargle.github.io/toxonomy/>. Every push to `main` that
passes the checks rebuilds the database, renders it with `scripts/build_site.py` and
publishes it to GitHub Pages. The site is static: one page per entity, vocabulary term,
protein family or fold, group, taxon and reference, a filterable entity index, and `toxonomy.db` / `toxonomy.json`
downloads. Links are relative, so `_site/index.html` also works opened straight from disk.

Facet assignments with no `ref_id` are shown as *uncited*, and a `pan-domain` facet that the
producer rows do not support is flagged on the entity page.

### Running it locally

A full local build and serve, from a clean checkout:

    uv sync
    uv run python scripts/build_db.py toxonomy.db
    uv run python scripts/build_site.py
    python3 -m http.server -d _site 8000   # then open http://localhost:8000

The server is stdlib, so it needs nothing from the project environment. Opening
`_site/index.html` from disk works too; the server mainly matters for serving directory
URLs the way GitHub Pages does.

Neither build step is incremental. After editing anything under `data/`, rerun
`build_db.py` and `build_site.py` before reloading the page. `toxonomy.db` and `_site/`
are both gitignored.

## What the seed data already shows

Running `scripts/queries.sql` and `scripts/reconcile.py` against the catalog:

- **Immunity proteins track how the toxin is encoded, not what it does.** A cognate
  immunity protein appears only for ribosomally encoded toxins — 10 protein entities
  and one RiPP, nisin with NisI. (Not every ribosomally encoded toxin has one: the producer of
  cinnamycin, another RiPP, methylates its own phosphatidylethanolamine instead.) No non-ribosomal peptide, polyketide, aminoglycoside,
  alkaloid or steroid glycoside in the catalog has one; they use target modification,
  target replacement, drug modification, efflux (the natamycin cluster carries two ABC
  exporters), a sequestering binding protein, or need no protection at all (penicillin,
  whose fungal producer has no peptidoglycan). A polyketide has no toxin gene for an
  immunity gene to pair with; a gene-encoded toxin does. This falls out of a two-table join with no clade term in it.
- **The membrane bilayer is the single most converged-on target**, by a widening margin:
  10 distinct protein families or folds across the 12 entities carrying `mt.membrane`, against
  6 across 7 for the tRNA anticodon loop, 5 across 11 for the sarcin/ricin loop and 3 across 3 for
  the NAD+ pool. Aggregated by target class, membrane attack has now drawn level with the
  translation apparatus at 15 folds each — but it reaches that total from 20 entities where
  translation needs 34, so the membrane is being rediscovered more often per entity recorded. That
  translation led at all reflects the catalog's history rather than biology, since the first round
  was translation-only. (These are distinct `fold` values in `homology.csv` over the entities
  carrying each target term; earlier versions of this paragraph mixed two different bases.)
- One protein family or fold in the catalog spans producer domains on the evidence of its own rows:
  MACPF/CDC, covering bacterial cholesterol-dependent cytolysins and animal perforin-2.
  The RIP fold also spans Bacteria and Eukaryota, across 6 entities. The aerolysin-like
  beta-PFT's `pan-domain` facet is now supported by its own rows, and SARM1 and Thoeris
  are supported at the protein-family level (a shared TIR domain across Eukaryota and Bacteria). Two
  entities still carry a `pan-domain` facet that neither their producer rows nor the
  entities sharing their protein family or fold support (bacterial gasdermin, short pAgo); the site flags each one.
- **Conotoxins are not one thing.** The first seed catalog held them as a single entity. The
  review by Robinson and Norton (2014) lists 34 superfamilies and groups, 20 cysteine
  frameworks and 11 pharmacological families, and neither framework nor pharmacology tracks
  descent, so the catalog now has one entity per superfamily with characterised activity
  (nine of them), plus four groups the review compares to other protein families (Kunitz
  inhibitors, phospholipase A2, neurotensin and vasopressin). Inside this one genus the
  convergence view lists six pairs aimed at the same target with no InterPro family in
  common: nicotinic receptors (A and S), potassium channels (conkunitzin, I2 and O1, in all
  three pairings) and sodium channels (I1 against M and O1). That records only the absence
  of a shared family; the review does not decide how the superfamilies are related. Eight
  of the thirteen score "patchy" only because cone snails are thinly sampled, which
  `reconcile.py` cannot tell from horizontal transfer.
- Two CdiA-CT toxins share the BECR fold and the same substrate but carry immunity
  proteins of unrelated folds — a beta-sandwich dimer against an alpha-solenoid monomer.
- Distribution scores over the 99 entities with producer rows, counted by the class
  `reconcile.py` prints before any semicolon: 49 single-record (not assessable), 28 patchy
  or HGT signature, 20 lineage-restricted and 2 pan-domain (saxitoxin, made by both a
  dinoflagellate and a cyanobacterium; the aerolysin-like beta-PFT, recorded from
  Aeromonas, Hydra, zebrafish and a fungus). A further annotation, not a class of its own,
  marks 3 entities as carried rather than made by some of their taxa: tetrodotoxin, the
  pederin family and the cardenolides of Apocynaceae. Producers per entity is still the
  binding constraint on the 49 that cannot be assessed at all.
- **A computed label can contradict its own sources.** `reconcile.py` scores valinomycin
  "patchy / HGT signature" on three *Streptomyces* producers thinly spread through a
  well-sampled genus, while Matter et al. (2009), sequencing the `vlm1` and `vlm2` genes
  in eight environmental strains, found the cluster's trees congruent with 16S and `trpB`
  and no sign of horizontal transfer. The facet is left uncited, as computed labels are,
  but the disagreement is the sampling artefact showing through rather than a finding.
- **Cardenolides are four entities, not one.** The first catalog entry lumped milkweed and
  foxglove, and `reconcile.py` scored it "patchy / HGT signature" (3 taxa, coverage 0.43),
  which reads as horizontal transfer. The enzyme that makes the first committed step, cleaving a
  sterol side chain to pregnenolone, says otherwise. Wang et al. (2026) place *Digitalis*
  (DlCYP87A4, DpCYP87A106) and *Erysimum* (EcCYP87A126) in the widespread CYP87A subfamily and the
  Apocynaceae (*Periploca* PsCYP87N10 to N12, *Calotropis* CpCYP87A103) in a separate clade that
  the P450 nomenclature committee named CYP87N. Carroll et al. (2023) show DlCYP87A4 to be a
  duplicate of a canonical CYP87A that no other Lamiales in the transcriptomes they surveyed
  carries. The catalog now has one entity per route, joined by the group *Cardenolides*, plus
  one for *Asclepias syriaca*, whose entry enzyme is not characterised in the sources cited.
  None of the four scores "patchy". *Digitalis* and *Erysimum* share a subfamily but stay
  separate, because the cited sources do not show a single recruitment; the view
  `v_step_divergence` lists the one step where the group's members differ.

## Intended direction

A DB-backed web service. The CSV-plus-rebuild arrangement is for the period while the
facets are still moving; once they settle, the loader becomes a migration path and the
tables get a web front end.

Next steps, roughly in order: more producers per entity — the backbone works but 52 of
102 entities currently have one recorded de novo producer or none, so `distribution_pattern` is not
yet assessable for them, and that is the binding constraint rather than entity count;
resolving the 12 taxa without a GTDB lineage and replacing the NCBI cladogram placeholder
with a GTDB-based tree; bulk ingestion from Toxinome, UniProt Tox-Prot,
MIBiG and DefenseFinder/PADLOC with InterPro accessions as the join key; and a second
thread — membrane-attacking toxins, where the pore-forming protein folds offer an independent
test of whether these facets generalize beyond translation.

Running alongside those: analysis of the catalog's own, rather than citation of somebody
else's. Almost every entity boundary here rests on a phylogeny or domain assignment published
in a paper, which the catalog cannot inspect and sometimes cannot even read; where the sources
disagree, or where a public database's resolution is coarser than the boundary, that is now
the binding constraint on how far the entity structure can be trusted. `docs/analysis.md`
records the cases that have accumulated and what a pipeline would have to do.

## License

- **Code** (`scripts/`, `schema/`): MIT, see `LICENSE`.
- **Catalog** (`data/`, `docs/`, this README and the generated website): CC BY-SA 4.0, see
  `LICENSE-DATA`. You may reuse it freely, commercially included, if you credit the project
  and release any adapted version under the same or a compatible license.

To credit it: "toxonomy, copyright (c) 2026 jeargle, https://github.com/jeargle/toxonomy,
licensed under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)", and say if
you changed anything.

### Data sources and credits

Every source below is public domain, CC0, CC BY or CC BY-SA, or is bibliographic fact. None
is non-commercial or no-derivatives, so none conflicts with CC BY-SA. Each asks for credit:

- **GTDB** (CC BY-SA 4.0): `taxon.gtdb_lineage` and `data/gtdb_release.txt`, from the release
  files at https://gtdb.ecogenomic.org/downloads. This share-alike condition is why the
  catalog as a whole carries the same license. Credit GTDB.
- **UniProt** (CC BY 4.0): the protein accessions cited in `homology.note`. Credit the UniProt
  Consortium.
- **InterPro and Pfam** (CC0): the accessions and entry names in `homology`. InterPro asks that
  you cite it.
- **Open Tree of Life** (CC0, where not limited by pre-existing terms of use): the OTT ids in
  `taxon.csv` and `data/tree_eukaryota.nwk`. Open Tree credits the source taxonomies behind
  OTT.
- **NCBI Taxonomy**: taxids, names and lineages. NCBI places no restrictions on the data, though
  some original submitters may claim rights in theirs.
- **PubMed and Crossref**: bibliographic metadata (authors, title, journal, DOI, PMID), which is
  fact. Abstracts are not stored. Citation data courtesy of the U.S. National Library of
  Medicine.

## Conventions

- "Bacteria and Archaea", never "prokaryote": the term names a grade, not a clade, and
  under the two-domain tree eukaryotes nest within Archaea.
- Source databases that use "prokaryotic" in field names keep the original string in a
  `source_term` column at ingestion, so the mapping back to the literature stays auditable.
- A `ref_id` on a facet row is a lightly checked citation, not a validation. It is a
  reference already linked to the entity whose PubMed abstract states or clearly implies the
  value; full texts were not read. Rows no abstract supports stay uncited, and
  `distribution_pattern` is left uncited on purpose because `reconcile.py` computes the
  evidence for it. Where a source contradicts a value, the row stays uncited and the
  disagreement is raised in review instead of being hidden.
- Target provenance is two layers, never one (`docs/targets.md`). `target_range` records
  where a target exists, once per vocabulary term; `susceptibility` records which clades
  one entity actually reaches through that target, with an `evidence` value saying what
  kind of observation stands behind the row. A toxin is not assumed to affect everything
  that carries its target, and a missing row means nothing was recorded. Both layers use
  `data/clade.csv`, keyed on NCBI taxid and storing the lineage path, and kept out of
  `taxon.csv` so that producer distribution scoring is unaffected.
- Groups are lists and entities are evidence (`docs/groups.md`). A group (`entity_group`,
  `entity_group_member`) names a chemical family or a producer group and lists real entities.
  It has no facets, producers or required citations, so it cannot be read as a claim of descent;
  `scripts/check.py` fails on a member that is not an entity. Biosynthetic-gene rows
  (`biosynthetic_gene`) are the small-molecule counterpart of the protein family or fold rows and
  are keyed on the producer, because convergence lives there. `enzyme_family` and `pathway_step` are
  curated labels that act as join keys, and `check.py` lists any entity whose producers use
  different enzyme families at one step, as a review list and not a failure.
- Protein family or fold labels (`homology.fold`) are the curated join key; InterPro and Pfam accessions are
  evidence under them, not the key, because InterPro entries sit at different levels (a
  superfamily, a family, a domain) and one label often spans several. An accession is
  recorded only after it is confirmed on a real UniProt protein of the entity, and the
  `note` says which. A row with no accession says why. An entity with several domains
  gets one row per domain, so a shared domain is visible to a convergence query (Thoeris
  is `TIR` and `SIR2`, not `TIR + SIR2`). `scripts/check.py` fails on a malformed
  accession, a repeated (entity, fold) pair, or one accession under two labels, and notes
  any composite `+` label still unsplit.
- Every catalog row is anchored to a published source: `data/reference.csv` carries the
  citation, DOI and PMID for each `ref_id`, and the other tables cite it by key.
