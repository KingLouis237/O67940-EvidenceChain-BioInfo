# W0W999 / SsFlA functional-anchor interpretation

## Candidate

- UniProt accession: `W0W999`
- UniProt entry: `FLA_STRSQ`
- Protein/locus aliases in the frozen UniProt record: `SsFlA`, `flA1`
- Organism: *Streptomyces* sp. MA37
- Final audit status: `direct_functional_anchor`

## Identity bridge

Current W0W999 is a reviewed UniProt protein carrying the aliases `SsFlA`
and `flA1`.

The frozen UniProt record cites PMID 36996195.

Within the frozen DALI/RCSB metadata layer, PDB entries `5LMZ` and `5B6I`
map to W0W999. The 2023 experimental study uses `5B6I` as the structural
representative for the experimentally evaluated SsFlA/SsFIA protein.

These observations provide a direct biological-identity bridge between the
experimentally tested protein and current W0W999.

The exact final recombinant assay construct has not been reconstructed in
this audit. The biochemical records therefore retain:

`construct_state = unclear`

## Direct biochemical evidence

### FAE0018 — fluorinase activity

Purified SsFlA/SsFIA was tested in a SAM-dependent reaction system
containing fluoride.

HPLC-MS analysis detected
5'-fluoro-5'-deoxyadenosine (5'-FDA).

This directly supports SAM-dependent fluorinase activity.

### FAE0019 — chlorinase activity

Purified SsFlA/SsFIA was tested in the corresponding reaction system with
chloride.

HPLC-MS analysis detected
5'-chloro-5'-deoxyadenosine (5'-ClDA).

This directly supports SAM-dependent chlorinase activity.

### FAE0020 — SAM-hydrolase activity

The same protein was also tested for the hydrolytic reaction.

Adenosine was detected as the reaction product.

This directly supports SAM-hydrolase activity.

## Multifunctionality

The three experimentally supported activities are deliberately retained as
separate evidence records.

W0W999 must therefore not be reduced to a mutually exclusive label such as
"fluorinase only", "chlorinase only" or "hydrolase only".

Within the experimental framework audited here, the same biological
candidate supports:

- fluoride-dependent SAM substitution;
- chloride-dependent SAM substitution;
- and SAM hydrolysis.

This makes W0W999 particularly informative for interpreting the O67940
structural neighborhood.

It demonstrates that membership in this structural family does not map
one-to-one onto a single nucleophile-dependent biochemical phenotype.

## Structural context

W0W999 was independently recovered in the high-Z O67940 DALI
neighborhood through PDB entries `5LMZ` and `5B6I`.

The structural relationship does not establish any of the three activities
by itself. Those functional claims come from the direct biochemical
evidence in FAE0018-FAE0020.

Conversely, the direct multifunctionality evidence shows why global
structural similarity within this neighborhood cannot be treated as a
unique classifier of hydrolase, chlorinase or fluorinase function.

## Candidate-level conclusion

W0W999 satisfies the frozen criteria for a `direct_functional_anchor`.

The direct anchor claim is:

> W0W999 / SsFlA is an experimentally demonstrated multifunctional
> SAM-utilizing enzyme with fluorinase, chlorinase and SAM-hydrolase
> activities under the reported experimental conditions.

For the O67940 analysis, W0W999 is therefore not merely another fluorinase
reference. It is an experimentally grounded demonstration that overlapping
catalytic phenotypes occur within the same structural family recovered by
the O67940 DALI search.

This classification does not establish:

- that O67940 possesses any of the three activities;
- that O67940 is similarly multifunctional;
- that global structural similarity predicts the relative rates or
  substrate preferences of these reactions;
- that the exact recombinant construct used in the assays is identical in
  every terminal/tag detail to current canonical W0W999;
- or that W0W999 and O67940 use identical catalytic mechanisms.
