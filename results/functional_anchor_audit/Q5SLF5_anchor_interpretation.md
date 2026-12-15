# Q5SLF5 / TTHA0338 functional-anchor interpretation

## Candidate

- UniProt accession: `Q5SLF5`
- UniProt entry: `RSAMH_THET8`
- Historical locus/protein label: `TTHA0338`
- Organism: *Thermus thermophilus*
- Final audit status: `direct_functional_anchor`

## Identity bridge

Current Q5SLF5 is a reviewed UniProt protein associated with the locus
label `TTHA0338`.

The frozen UniProt record contains the `TTHA0338` locus alias and cites
PMID 36996195.

The frozen DALI/RCSB metadata layer links PDB `2CW5` to Q5SLF5, and the
2023 experimental study uses `2CW5` as the TTHA0338 structural
representative.

These observations resolve the biological candidate identity sufficiently
to connect the experimentally tested TTHA0338 protein to current Q5SLF5.

The exact final recombinant assay construct has not been reconstructed,
including possible affinity-tag or terminal details. The biochemical
evidence therefore retains:

`construct_state = unclear`

## Direct biochemical evidence

### FAE0017 — SAM-hydrolase activity

Purified TTHA0338 was tested in vitro with
S-adenosyl-L-methionine (SAM).

The reaction mixture was analysed by HPLC-MS.

Adenosine was detected as the reaction product, and the authors assigned
TTHA0338 as a SAM hydrolase.

This is direct biochemical evidence that the Q5SLF5/TTHA0338 biological
candidate can catalyse SAM hydrolysis under the reported experimental
conditions.

## Functional boundary

No separate negative chlorinase or fluorinase evidence record was created
for Q5SLF5 in this audit.

The current UniProt record contains a stronger functional annotation, but
the primary article inspected here does not state the negative
chlorinase/fluorinase comparison for TTHA0338 as explicitly as it does for
MJ1651.

The evidence-calibrated anchor claim is therefore restricted to the
experimentally demonstrated SAM-hydrolase activity.

Absence of a separate negative evidence record must not be interpreted as
evidence that Q5SLF5 possesses halogenase activity.

## Structural context

Q5SLF5 was independently recovered in the O67940 high-Z DALI
neighborhood through PDB `2CW5`.

This provides structural-family context but does not itself establish
biochemical activity.

The functional classification is based on the direct biochemical assay in
FAE0017.

## Candidate-level conclusion

Q5SLF5 satisfies the frozen criteria for a `direct_functional_anchor`.

The direct anchor claim is:

> Q5SLF5 / TTHA0338 is an experimentally demonstrated SAM hydrolase under
> the reported assay conditions.

For the O67940 comparative analysis, Q5SLF5 therefore provides an
additional experimentally grounded hydrolase reference within the high-Z
structural neighborhood.

This classification does not establish:

- that O67940 is a SAM hydrolase;
- that Q5SLF5 lacks every possible chlorinase or fluorinase activity;
- that structural similarity to 2CW5 determines O67940 function;
- that the exact recombinant construct state is identical to the current
  canonical sequence;
- or that the Q5SLF5 catalytic mechanism transfers directly to O67940.
