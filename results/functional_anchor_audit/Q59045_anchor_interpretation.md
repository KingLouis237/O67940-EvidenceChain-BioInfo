# Q59045 / MJ1651 functional-anchor interpretation

## Candidate

- UniProt accession: `Q59045`
- UniProt entry: `RSAMH_METJA`
- Historical locus/protein label: `MJ1651`
- Organism: *Methanocaldococcus jannaschii*
- Final audit status: `direct_functional_anchor`

## Identity bridge

Current Q59045 is a reviewed UniProt protein associated with the historical
locus label `MJ1651`.

The frozen UniProt record contains the `MJ1651` alias and cites PMID
36996195.

Within the frozen DALI/RCSB metadata layer, structures `22UY` and `2F4N`
map to Q59045. The 2023 experimental study refers to MJ1651 and includes
`2F4N` as the corresponding structural representative.

These observations are sufficient to connect the experimentally tested
MJ1651 biological candidate to current Q59045.

The exact final recombinant assay construct, including any affinity tag,
terminal extension or other expression-derived modification, has not been
reconstructed in this audit. The biochemical evidence therefore retains:

`construct_state = unclear`

This uncertainty concerns the experimental construct state rather than the
candidate identity.

## Direct biochemical evidence

### FAE0014 — SAM-hydrolase activity

Purified MJ1651 was tested in vitro with
S-adenosyl-L-methionine (SAM).

Reaction products were analysed by HPLC-MS and the study also reported
kinetic analysis.

Adenosine was detected as the reaction product, and the authors assigned
MJ1651 as a SAM hydrolase.

This provides direct biochemical evidence that the Q59045/MJ1651
biological candidate can catalyse SAM hydrolysis under the reported
experimental conditions.

The primary paper uses EC `3.13.1.8` for this activity, whereas the current
UniProt record uses EC `3.13.2.3`. The audit therefore anchors the
experimentally observed reaction rather than treating the historical EC
number as a separate biochemical function.

## Deliberately tested alternative activities

### FAE0015 — chlorinase activity

The experimental study evaluated MJ1651 within the same
SAM-dependent halogenase/hydrolase functional framework.

The authors report MJ1651 as a SAM hydrolase rather than a chlorinase.

This is treated as contradictory evidence for the claim that MJ1651 has
chlorinase activity under the reported assay conditions.

It must not be expanded into the stronger claim that chlorination is
chemically impossible for the protein under every conceivable condition.

### FAE0016 — fluorinase activity

The same study reports MJ1651 as a SAM hydrolase rather than a fluorinase.

This is therefore a deliberately tested negative result rather than an
absence of evidence.

The supplementary assay configuration has not been frozen locally in this
audit, so no more specific claim about fluoride concentration, detection
limit or untested reaction conditions is made.

## Structural context

Q59045 was recovered independently in the O67940 high-Z DALI neighborhood.

The DALI neighborhood includes both `22UY` and `2F4N` for this UniProt
candidate, and `22UY` is one of the redundancy-controlled PDB25
representatives recovered in the structural search.

This structural relationship is important comparative context, but it does
not itself establish SAM-hydrolase activity. The functional classification
comes from the direct biochemical evidence above.

## Candidate-level conclusion

Q59045 satisfies the frozen criteria for a `direct_functional_anchor`.

The direct anchor claim is:

> Q59045 / MJ1651 is an experimentally demonstrated SAM hydrolase, while
> chlorinase and fluorinase activities were not supported under the reported
> experimental conditions.

For the O67940 analysis, Q59045 therefore provides an experimentally
grounded hydrolase reference within the same broad structural neighborhood.

This classification does not establish:

- that O67940 is a SAM hydrolase;
- that structural similarity to Q59045 determines catalytic activity;
- that chlorinase or fluorinase chemistry is impossible for Q59045 under
  every possible assay condition;
- that the exact recombinant construct used in the biochemical study was
  identical in all terminal/tag details to the current canonical sequence;
- or that the Q59045 mechanism transfers directly to O67940.
