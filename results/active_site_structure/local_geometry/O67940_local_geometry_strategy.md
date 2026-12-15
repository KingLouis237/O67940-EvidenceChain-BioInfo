# O67940 local catalytic-geometry strategy

Date frozen: 2026-12-15

Repository checkpoint before geometry analysis:

`5fcf8c6` — `Freeze experimental structures for local catalytic geometry`

## 1. Purpose

The preceding structural-neighbour and functional-evidence analyses showed that strong global structural similarity around O67940 spans experimentally supported SAM-hydrolase, chlorinase, fluorinase and multifunctional phenotypes.

Therefore global fold similarity alone is not sufficiently function-discriminative.

The next analysis asks whether the **local three-dimensional architecture** around prospectively mapped mechanistic landmarks provides additional evidence.

The analysis is designed before any local-distance results are calculated.

No composite hydrolase, chlorinase or fluorinase score will be created after inspection of the data.

---

## 2. Primary biological questions

### 2.1 HAT/SAM-hydrolase-related architecture

Does the predicted O67940 D69/R76/H126 region adopt a local geometry broadly compatible with the experimentally characterized PH0463 D68/R75/H127 network?

This comparison tests structural compatibility only.

It does not establish that O67940 performs SAM hydrolysis or uses the same catalytic mechanism.

### 2.2 Historical halogenase-pocket architecture

How are the prospectively mapped O67940 V67/G127 positions organized relative to the corresponding experimentally anchored positions in SalL and FDAS?

Prospective correspondences:

- O67940 V67 ↔ SalL Y70 ↔ FDAS T75
- O67940 G127 ↔ SalL G131 ↔ FDAS S158

Because these residues are chemically non-equivalent, their side chains will not be treated as atom-for-atom equivalents.

Backbone placement, local pocket context and ligand-relative geometry will be emphasized instead.

---

## 3. Structural inputs

### O67940

Canonical predicted structure:

`data/alphafold/AF-O67940-F1-model_v6.pdb`

The validated model contains residues 1–251 as one chain.

No oligomeric state will be inferred or constructed from this monomer solely to match the experimental reference proteins.

### PH0463 / O58212

Experimental structure:

`data/pdb/2WR8.cif`

Legacy compatibility representation:

`data/pdb/2WR8.pdb`

Ligand state:

SAH-containing experimental structure.

Primary mechanistic landmarks:

- Asp68
- Arg75
- His127

### Wild-type SalL / A4X3Q0

Experimental structure:

`data/pdb/2Q6I.cif`

Legacy compatibility representation:

`data/pdb/2Q6I.pdb`

Primary mapped landmarks:

- Tyr70
- Gly131

The wild-type structure is used rather than the Y70T mutant 2Q6O.

### FDAS / Q70GK9

Experimental structure:

`data/pdb/1RQP.cif`

Legacy compatibility representation:

`data/pdb/1RQP.pdb`

Primary mapped landmarks:

- Thr75
- Ser158

SAM is present in the deposited experimental structure.

---

## 4. Residue-numbering convention

Experimental mechanistic landmarks will be addressed using:

`auth_asym_id + auth_seq_id + auth_comp_id`

The corresponding mmCIF `label_asym_id` and `label_seq_id` will be retained as explicit metadata.

This is necessary because sequence-label numbering is not necessarily identical to author/PDB numbering.

The pre-analysis audit established:

### 2WR8

- Asp68: auth A:ASP68; label A:ASP71
- Arg75: auth A:ARG75; label A:ARG78
- His127: auth A:HIS127; label A:HIS130

### 2Q6I

- Tyr70: auth A:TYR70; label A:TYR70
- Gly131: auth A:GLY131; label A:GLY131

### 1RQP

Thr75 and Ser158 use identical author and label numbering in all three deposited protein chains:

- Thr75: auth A:THR75; label A:THR75
- Thr75: auth B:THR75; label B:THR75
- Thr75: auth C:THR75; label C:THR75
- Ser158: auth A:SER158; label A:SER158
- Ser158: auth B:SER158; label B:SER158
- Ser158: auth C:SER158; label C:SER158

Bare residue integers without an associated structure, chain and numbering convention will not be used in the analysis tables.

---

## 5. Biological-assembly policy

Experimental assembly context will be taken from biological assembly 1.

Prospectively selected states:

- 2WR8: C3 homotrimer
- 2Q6I: C3 homotrimer
- 1RQP: author-assigned A6 homohexamer

All symmetry-equivalent experimental active sites will be retained.

No single copy will be selected because it gives the most favorable similarity to O67940.

Where equivalent sites produce multiple geometric measurements, the individual values and their range/distribution will be reported.

O67940 will remain a monomeric predicted model for this analysis.

Therefore O67940 interface-level geometry is formally unresolved unless supported independently by later evidence.

---

## 6. Structural-alignment policy

Whole-chain structural alignment will be performed using the existing TM-align installation.

The alignment will be determined using the complete comparable protein chains, not the catalytic landmarks alone.

No local active-site-guided structural fitting will be used as the primary comparison because that could artificially optimize the geometry being tested.

The TM-align transformation and raw output will be retained.

Internal pairwise geometric measurements that do not require superposition will be preferred where possible.

---

## 7. Primary geometry: D/R/H network

The PH0463 D68/R75/H127 network and O67940 D69/R76/H126 region will be compared at several levels.

### 7.1 Backbone topology

For each structure, calculate the three pairwise C-alpha distances:

- D ↔ R
- D ↔ H
- R ↔ H

These quantities are alignment-independent and test the relative placement of the three residues.

### 7.2 C-beta topology

Because Asp, Arg and His all contain C-beta atoms, calculate the corresponding three pairwise C-beta distances.

These measurements quantify side-chain-root spacing while remaining less sensitive than terminal side-chain atom positions.

### 7.3 Functional-group heavy-atom proximity

Calculate minimum heavy-atom distances between:

Asp carboxylate:

- OD1
- OD2

Arg guanidinium group:

- NE
- NH1
- NH2

His imidazole nitrogens:

- ND1
- NE2

Prospectively reported pair classes:

- Asp ↔ Arg
- Asp ↔ His
- Arg ↔ His

For each pair class, both the minimum atom-pair distance and the identity of the atoms producing that minimum will be retained.

These are geometric contacts only.

A short heavy-atom distance in predicted O67940 coordinates will not by itself be called a hydrogen bond or catalytic interaction.

### 7.4 Terminal-group centroid geometry

For robustness against equivalent terminal-atom labeling, geometric centroids will also be calculated for:

- Asp carboxylate oxygens
- Arg guanidinium nitrogens
- His imidazole nitrogens

Pairwise centroid distances will be reported.

This is secondary to the atom-level measurements but prevents interpretation from depending only on OD1 versus OD2 or NH1 versus NH2 naming.

---

## 8. Structural-confidence and coordinate-quality calibration

### 8.1 O67940 per-residue pLDDT

The AlphaFold per-residue confidence values for:

- V67
- D69
- R76
- H126
- G127

will be extracted and reported with the geometry results.

pLDDT will be used as local model-confidence context.

Backbone-level interpretations will be considered more robust than exact predicted terminal-side-chain orientations.

No AlphaFold side-chain position will be treated as experimentally observed.

### 8.2 O67940 predicted aligned error

Because the analysis depends on the relative placement of residues that are separated in sequence, pLDDT alone is insufficient.

The existing AlphaFold predicted aligned error matrix will therefore be used to report the relative-position confidence for all pairwise relations among:

- V67
- D69
- R76
- H126
- G127

For every residue pair, both directed PAE values will be retained:

- PAE(i, j)
- PAE(j, i)

because the AlphaFold PAE matrix need not be symmetric.

Mean or maximum pairwise PAE may be reported only as descriptive summaries.

PAE will not be converted into a functional score or used as a biochemical classifier.

### 8.3 Experimental coordinate-quality context

For the experimental reference structures, the geometry outputs will retain relevant coordinate-quality metadata where available, including:

- experimental resolution;
- atom occupancy;
- atomic B-factor;
- alternate-conformation identifier;
- chain and biological-assembly identity.

These quantities provide structural context but will not be converted into an artificial positional-uncertainty estimate.

B-factors will not be treated as directly equivalent to AlphaFold pLDDT or PAE.

---

## 9. Halogenase-pocket comparison

The mapped positions:

- O67940 V67
- SalL Y70
- FDAS T75

and:

- O67940 G127
- SalL G131
- FDAS S158

will first be compared through backbone geometry.

Primary comparable atoms:

- N
- CA
- C
- O

C-beta will also be used for V67, Y70, T75 and S158 where present.

Gly127/Gly131 lack C-beta and will therefore not be assigned an artificial pseudo-C-beta for the primary analysis.

Chemically non-equivalent terminal side chains will not be directly scored as equivalent.

---

## 10. Ligand-relative geometry

Experimental ligand coordinates will be used as geometric references.

Before any ligand-distance calculation is performed, a ligand atom-identity registry will be created and frozen.

For each selected experimental ligand, that registry will record at minimum:

- PDB entry;
- biological-assembly/site identity;
- ligand residue/component identifier;
- author chain where applicable;
- ligand atom name;
- chemical role of the atom;
- whether the atom is part of the cross-reference comparison;
- and the reason for inclusion.

The registry will be fixed before inspection of ligand-distance results so that ligand atoms cannot be selected post hoc because they produce a favorable geometry.

The primary chemically homologous reference point will be the **adenosyl 5-prime carbon** where it is present and unambiguously identifiable in the experimental ligand.

Exact coordinate atom identifiers will be verified from the chemical-component/coordinate records before numerical calculation and recorded in the output metadata.

Secondary chemistry-specific atoms may include:

- sulfur in SAM or SAH;
- chlorine in the SalL 5CD product;
- sulfur in methionine where relevant.

These chemistry-specific measurements will not be treated as directly interchangeable across different reaction states.

For each experimental reference, mapped landmark-to-ligand distances will be reported where chemically interpretable.

---

## 11. Projected-ligand probe for O67940

O67940 contains no experimentally observed bound ligand.

For each pre-specified experimental reference that passes the ligand-identity and structural-alignment validation gates, the registered reference ligand will be transformed into the O67940 coordinate frame using the fixed whole-chain TM-align transformation.

The same prospectively defined transformation and measurement rules will be used across eligible references.

If a reference cannot be transformed or interpreted reliably, it will remain in the output with an explicit failure or not-applicable reason rather than being silently omitted.

References will not be selectively included or excluded because their projected geometry appears more or less favorable to a particular functional interpretation.

Such transformed ligand coordinates are only a **geometric probe**.

They are not:

- a docking result;
- a predicted bound pose;
- evidence that the ligand binds O67940;
- evidence of substrate specificity.

Any distance from O67940 residues to a transformed reference ligand will be explicitly labeled as projected-reference geometry.

---

## 12. Interface context

For the experimental biological assemblies, ligand and landmark environments will be inspected across subunit boundaries.

For each experimentally observed ligand site, nearby protein atoms will retain their chain-of-origin identity.

This allows distinction between:

- intrachain contacts;
- interchain/interface contacts.

No corresponding O67940 interface will be manufactured for comparison.

If an experimentally important interaction depends on another subunit, the O67940 equivalent will be recorded as unresolved by the current monomeric model rather than assumed absent.

---

## 13. Experimental water context

For PH0463, crystallographic waters near the experimentally anchored D68/R75/H127/SAH region may be reported as contextual evidence.

The nearest-water distances may be recorded prospectively.

Water positions will not be used to assign O67940 function because the AlphaFold model contains no experimental solvent coordinates.

A predicted absence of water will therefore not be interpreted biologically.

---

## 14. Symmetry-equivalent experimental sites

Where an experimental biological assembly contains multiple equivalent sites:

- all sites will be measured;
- individual values will be retained;
- summary statistics may include minimum, maximum, mean and standard deviation;
- no site will be selected solely because it best resembles O67940.

Variation among crystallographically or symmetry-related copies will provide an empirical indication of structural variability in the experimental reference.

---

## 15. Output layers

The quantitative analysis should generate at minimum:

1. a structure/residue identity registry;
2. a residue-numbering mapping table;
3. a D/R/H backbone-distance table;
4. a D/R/H side-chain-contact table;
5. a terminal-group centroid table;
6. an AlphaFold landmark-confidence table;
7. a halogenase-position backbone-geometry table;
8. a ligand-relative geometry table;
9. an interface-context table;
10. a validation/QC table.

Raw TM-align outputs and transformation information will also be retained.

---

## 16. Interpretation hierarchy

Evidence will be interpreted in the following order:

1. experimentally observed reference geometry;
2. alignment-independent backbone geometry;
3. O67940 predicted backbone geometry;
4. O67940 predicted side-chain geometry;
5. projected-reference ligand geometry;
6. functional inference.

These levels must not be collapsed into one another.

---

## 17. Claims that this analysis may support

Depending on the results, the analysis may support statements such as:

- the O67940 mapped D/R/H positions adopt a geometry broadly similar to or different from the experimentally characterized PH0463 network;
- the historical V67/G127 positions occupy a pocket geometry more or less compatible with particular experimentally characterized reference architectures;
- specific experimentally observed reference interactions depend on oligomeric interfaces that cannot currently be evaluated for monomeric O67940;
- local structural evidence increases or decreases confidence in a mechanistic interpretation.

---

## 18. Claims that this analysis cannot establish

This analysis cannot by itself establish:

- O67940 enzymatic activity;
- O67940 substrate specificity;
- O67940 physiological function;
- O67940 oligomeric state;
- identical catalytic mechanism to PH0463;
- chlorinase activity;
- fluorinase activity;
- SAM-hydrolase activity;
- true ligand binding to O67940;
- or an experimentally validated hydrogen-bond network in O67940.

Biochemical validation would still be required for definitive activity assignment.

---

## 19. Anti-drift rule

Additional structural analyses will only be added if they answer at least one of the following:

1. Does the analysis distinguish hydrolase/HAT-related architecture from halogenase-related architecture?
2. Does it test whether the historical V67/G127 argument remains structurally meaningful?
3. Does it materially change the functional resolution that can legitimately be assigned to O67940?

If none applies, the analysis will not be added.

Molecular dynamics, docking campaigns, Rosetta modeling, AlphaFold-Multimer and additional structural-search engines are outside the current analysis unless a specific unresolved result later demonstrates that they are necessary.
