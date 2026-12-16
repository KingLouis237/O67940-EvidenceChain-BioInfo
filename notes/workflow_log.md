# Workflow log - Methods in Bioinformatics re-analysis

## Project aim

This project critically reviews and performs a modern re-analysis of the structure-guided protein function prediction workflow from Mazumder and Vasudevan (2008), using O67940_AQUAE as the case-study protein.

## Directory structure

- `data/`: raw downloaded input files and database records
- `scripts/`: reusable analysis scripts
- `results/`: processed outputs and summary tables
- `figures/`: exported plots, screenshots, and visual outputs
- `notes/`: interpretation notes, workflow decisions, and logs

## Step 1 — UniProt current record retrieval

Date: 2026-05-26

Files generated:

- `data/O67940_AQUAE.fasta`
- `data/O67940_uniprot_record.json`
- `data/O67940_uniprot_record_pretty.json`
- `scripts/parse_uniprot_O67940.py`
- `results/uniprot_O67940_record_summary.txt`
- `notes/step1_uniprot_current_record_interpretation.md`

Main finding:

The current UniProtKB record for O67940_AQUAE remains unreviewed, is still named “Uncharacterized protein,” has PE=3 inferred from homology, and lacks UniProt FUNCTION, GO, and PDB cross-references. However, it includes InterPro, Pfam, eggNOG, KEGG, and AlphaFoldDB cross-references, supporting further modern family/domain and predicted-structure analysis.

## Step 2 — InterPro/Pfam metadata retrieval

Date: 2026-05-26

Files generated:

- `scripts/fetch_interpro_pfam_metadata.py`
- `data/interpro_pfam/*.json`
- `results/O67940_interpro_pfam_metadata.tsv`
- `notes/step2_interpro_pfam_metadata_summary.md`

Main status:

InterPro and Pfam metadata were successfully retrieved for all cross-references found in the current UniProtKB record for O67940_AQUAE. The first attempt failed because of a temporary WSL/DNS name-resolution issue, but rerunning the workflow after restarting Ubuntu succeeded.

Main finding from Step 2:

Modern InterPro/Pfam metadata assigns O67940_AQUAE to the S-adenosyl-L-methionine hydroxide adenosyltransferase family, with predicted N-terminal and C-terminal SAM_HAT domains. This supports broad SAM-related family/domain membership, but does not resolve whether the protein is specifically a chlorinase, fluorinase, or broader halogenase.

## Report organization setup

Date: 2026-05-26

Files added:

- `report/report_skeleton.md`
- `report/workflow_to_report_map.md`
- `notes/project_logic_for_beginners.md`

Purpose:

These files connect the computational workflow to the final article structure required for the course. The report skeleton follows the expected scientific article format: Introduction, Materials and Methods, Results, Discussion, Conclusion, and References. The workflow-to-report map records where each raw file, script, processed result, and interpretation note will appear in the final report.

## Step 3 — AlphaFoldDB file discovery

Date: 2026-05-26

Initial note:

Hardcoded AlphaFoldDB v4 download links returned 127-byte files, which were too small to be valid PDB/mmCIF/PAE files. These files were treated as invalid and discarded. The workflow was corrected to query the AlphaFoldDB API endpoint for O67940 first, then download the current URLs reported by the API.

Reason:

This is more reproducible because the correct AlphaFoldDB filenames and file versions should be discovered from the AlphaFoldDB entry/API rather than assumed manually.

Step 3 update:

The AlphaFoldDB API endpoint for O67940 was queried and returned `latestVersion: 6`. The correct current model URLs are v6 files, not v4 files. The workflow therefore uses the API-reported v6 PDB, mmCIF, binary CIF, and predicted aligned error JSON files.

## Step 3 — AlphaFoldDB predicted structure retrieval

Date: 2026-05-26

Files generated:

- `data/alphafold/O67940_alphafold_api_prediction.json`
- `data/alphafold/O67940_alphafold_api_prediction_pretty.json`
- `data/alphafold/AF-O67940-F1-model_v6.pdb`
- `data/alphafold/AF-O67940-F1-model_v6.cif`
- `data/alphafold/AF-O67940-F1-model_v6.bcif`
- `data/alphafold/AF-O67940-F1-predicted_aligned_error_v6.json`
- `scripts/summarize_alphafold_plddt.py`
- `results/alphafold/O67940_alphafold_plddt_summary.txt`

Main logic:

The current UniProtKB record links O67940_AQUAE to AlphaFoldDB but not to PDB. The AlphaFoldDB API was queried first to avoid assuming a model version manually. The API returned `latestVersion: 6`, so the v6 structure and confidence files were downloaded. This provides a modern predicted-structure evidence layer for the query protein itself.

## Step 3 — AlphaFold PAE confidence analysis

Date: 2026-05-26

Files generated:

- `scripts/summarize_alphafold_pae.py`
- `results/alphafold/O67940_alphafold_pae_summary.txt`
- `notes/alphafold/pae_explanation_and_plan.md`

Purpose:

After summarizing pLDDT local confidence, the PAE file was analyzed to assess confidence in the relative positioning of residues/regions in the AlphaFoldDB model. This is important because O67940_AQUAE has predicted N-terminal and C-terminal SAM_HAT domains, and high local pLDDT alone does not guarantee confident domain-domain orientation.

## Step 3 — Domain-boundary-based PAE refinement
Files generated:

- `notes/alphafold/domain_boundaries_from_uniprot.md`
- `scripts/summarize_alphafold_pae_by_domain.py`
- `results/alphafold/O67940_alphafold_pae_by_domain_summary.txt`

Purpose:

The initial PAE analysis used a rough half-protein split. The UniProt JSON `features` field was inspected and provided specific domain coordinates: residues 3–148 for the N-terminal SAM_HAT domain and residues 171–246 for the C-terminal SAM_HAT domain. These coordinates were then used to calculate a more biologically meaningful domain-level PAE summary.

Step 3 interpretation update:

Domain-level PAE analysis using UniProt-derived domain boundaries showed low internal PAE for both the N-terminal SAM_HAT domain and C-terminal SAM_HAT domain, and a low between-domain mean PAE of 4.03 Å. This suggests that the AlphaFoldDB v6 model is confident enough for downstream structural comparison, while still not proving enzymatic activity or substrate specificity.

## Reproducibility upgrade

Date: 2026-05-26

Files generated or updated:

- `environment.yml`
- `metadata/source_provenance.tsv`
- `metadata/checksums_sha256.txt`
- `metadata/README.md`
- `.gitignore`
- `README.md`

Purpose:

This upgrade improves reproducibility by recording the conda environment, source provenance, file checksums, and project-level documentation. This is important because the re-analysis depends on external databases and APIs whose contents and file versions can change over time.

## Step 4 — Reference PDB structure retrieval

Date: 2026-05-26

Purpose:

The original paper used 2Q6O and 1RQP as key reference structures for interpreting O67940_AQUAE. This step retrieves both structures from RCSB PDB in mmCIF and PDB formats so they can be used for structural comparison and residue mapping.

Planned files:

- `data/pdb/2Q6O.cif`
- `data/pdb/2Q6O.pdb`
- `data/pdb/1RQP.cif`
- `data/pdb/1RQP.pdb`
- `notes/pdb/reference_structure_retrieval_note.md`

## Step 4 — Reference PDB structure retrieval

Date: 2026-05-26

Files generated:

- `scripts/fetch_reference_pdb_structures.py`
- `data/pdb/2Q6O.cif`
- `data/pdb/2Q6O.pdb`
- `data/pdb/1RQP.cif`
- `data/pdb/1RQP.pdb`
- `results/pdb/reference_structure_download_summary.tsv`
- `notes/pdb/reference_structure_retrieval_note.md`

Purpose:

The original article used 2Q6O and 1RQP as key reference structures for interpreting O67940_AQUAE. This step retrieves both structures from RCSB PDB in mmCIF and PDB formats, validates file sizes and ATOM records, and prepares them for structural comparison and residue mapping.

## Step 4B — Reference structure content inspection

Date: 2026-05-26

Files generated:

- `scripts/inspect_reference_pdb_contents.py`
- `results/pdb/reference_pdb_chain_summary.tsv`
- `results/pdb/reference_pdb_heteroatom_summary.tsv`
- `notes/pdb/reference_structure_content_inspection_note.md`

Purpose:

After downloading the reference structures 2Q6O and 1RQP, the workflow inspected their protein chains and HETATM records. This step is necessary because PDB files may contain multiple chains and non-protein molecules. The inspection helps decide which chains and ligands are relevant for structural comparison and residue mapping.

Step 4B interpretation update:

Reference structure inspection showed that 2Q6O contains chains A and B, each with 269 residues, while 1RQP contains chains A, B, and C, each with 291 residues. Both structures contain SAM, and 2Q6O also contains CL. This confirms relevant ligand/cofactor context but also shows that downstream comparison should use representative chains rather than full multi-chain PDB files.

## Step 4C — Representative chain sequence extraction

Date: 2026-05-26

Files generated:

- `scripts/extract_structure_chain_sequences.py`
- `data/reference_sequences/O67940_2Q6O_1RQP_chainA_sequences.fasta`
- `results/pdb/reference_chainA_sequence_summary.tsv`
- `notes/pdb/chain_sequence_extraction_note.md`

Purpose:

The reference structures contain multiple protein chains. This step extracts chain A sequences from the AlphaFold model, 2Q6O, and 1RQP to prepare a clean sequence set for alignment and functional-residue mapping.

## Step 5A — Chain A structure extraction

Date: 2026-05-26

Files generated:

- `scripts/extract_chainA_structure_files.py`
- `data/structure_chains/O67940_AQUAE_AlphaFold_chainA.pdb`
- `data/structure_chains/2Q6O_chainA.pdb`
- `data/structure_chains/1RQP_chainA.pdb`
- `results/structure_chains/chainA_structure_extraction_summary.tsv`
- `notes/structure_chains/chainA_structure_extraction_note.md`

Purpose:

The reference PDB files contain multiple chains. This step extracts representative chain A protein ATOM records from O67940_AQUAE, 2Q6O, and 1RQP to prepare clean inputs for structural alignment. HETATM records are excluded at this stage to keep the first structural comparison focused on protein coordinates only.

## Step 5B — TM-align installation

Date: 2026-05-27

Purpose:

TM-align was installed in the active `methods_bioinfo` conda environment using Bioconda/conda-forge so that pairwise structural comparisons can be performed reproducibly.

Command used:

`conda install -c bioconda -c conda-forge tmalign`

Verification commands:

`which TMalign`
`which tmalign`
`ls $CONDA_PREFIX/bin | grep -i tmalign`
`TMalign 2>&1 | head -20`

A separate installation note was created at:

`notes/structure_chains/tmalign_installation_note.md`

Step 5B verification update:

TM-align was successfully installed and verified in the `methods_bioinfo` conda environment.

Executable:

`/home/abane_ashu/miniconda3/envs/methods_bioinfo/bin/TMalign`

Installed command name:

`TMalign`

Version reported by help output:

`TM-align Version 20240303`

No lowercase `tmalign` executable was found, so downstream scripts should call `TMalign`.

## Step 5C — TM-align runtime failure

Date: 2026-05-27

TM-align was installed and recognized as `TMalign` version 20240303. However, when run on the first pairwise comparison, it failed with `Illegal instruction (core dumped)` and exit code 132. The input PDB files were checked and contained valid ATOM records, so the failure is likely a binary/CPU compatibility issue rather than a structure-file problem. No structural alignment result was interpreted from this failed run.

Step 5B correction:

The initially installed TM-align build reporting Version 20240303 crashed during real alignment with `Illegal instruction (core dumped)` and exit code 132. An older Bioconda package was installed with:

`conda install -y -c bioconda -c conda-forge tmalign=20220227`

The resulting executable still runs as `TMalign` and reports `TM-align Version 20220412`. A test alignment between O67940_AQUAE AlphaFold chain A and 2Q6O chain A completed successfully with exit code 0. This working version will be used for downstream pairwise structural comparisons.

Step 5C interpretation update:

Pairwise TM-align comparisons completed successfully with the working TM-align version. O67940_AQUAE aligned over 250 residues to both 2Q6O and 1RQP, with RMSD 2.01 Å in both comparisons. The TM-score normalized by the reference structure was higher for 2Q6O (0.85311) than for 1RQP (0.78998), suggesting stronger global fold similarity to 2Q6O. This was interpreted only as structural evidence, not as proof of chlorinase or fluorinase activity.

## Step 6A — MAFFT setup for sequence alignment

Date: 2026-05-27

Purpose:

MAFFT was selected for multiple sequence alignment of the extracted chain A sequences from O67940_AQUAE, 2Q6O, and 1RQP. This alignment will support residue mapping, which is necessary because global structural similarity does not by itself prove enzyme activity or substrate specificity.

## Step 6 — MAFFT sequence alignment

Date: 2026-05-27

Files generated:

- `results/sequence_alignment/O67940_2Q6O_1RQP_chainA_mafft_alignment.fasta`
- `scripts/summarize_mafft_alignment.py`
- `results/sequence_alignment/O67940_2Q6O_1RQP_alignment_summary.tsv`
- `notes/sequence_alignment/mafft_alignment_note.md`

Purpose:

The extracted chain A sequences from O67940_AQUAE, 2Q6O, and 1RQP were aligned using MAFFT. This prepares the workflow for functional-residue mapping, which is needed because structural similarity alone cannot establish substrate specificity.

## Step 6 — MAFFT sequence alignment

Date: 2026-05-27

Files generated:

- `results/sequence_alignment/O67940_2Q6O_1RQP_chainA_mafft_alignment.fasta`
- `scripts/summarize_mafft_alignment.py`
- `results/sequence_alignment/O67940_2Q6O_1RQP_alignment_summary.tsv`
- `notes/sequence_alignment/mafft_installation_note.md`
- `notes/sequence_alignment/mafft_alignment_note.md`
- `notes/sequence_alignment/mafft_alignment_interpretation.md`

Purpose:

The extracted chain A sequences from O67940_AQUAE, 2Q6O, and 1RQP were aligned using MAFFT v7.525. The alignment supports residue mapping across the query and reference proteins. Pairwise identity from the alignment showed that O67940_AQUAE is nearly equally similar to 2Q6O and 1RQP at the global sequence level, so functional interpretation must move to residue-level mapping.

## Step 6 — MAFFT sequence alignment

Date: 2026-05-27

Files generated:

- `results/sequence_alignment/O67940_2Q6O_1RQP_chainA_mafft_alignment.fasta`
- `scripts/summarize_mafft_alignment.py`
- `results/sequence_alignment/O67940_2Q6O_1RQP_alignment_summary.tsv`
- `notes/sequence_alignment/mafft_installation_note.md`
- `notes/sequence_alignment/mafft_alignment_note.md`
- `notes/sequence_alignment/mafft_alignment_interpretation.md`

Purpose:

The extracted chain A sequences from O67940_AQUAE, 2Q6O, and 1RQP were aligned using MAFFT v7.525. The alignment supports residue mapping across the query and reference proteins. Pairwise identity from the alignment showed that O67940_AQUAE is nearly equally similar to 2Q6O and 1RQP at the global sequence level, so functional interpretation must move to residue-level mapping.

## Step 7 — Functional-residue mapping using MAFFT alignment

Date: 2026-05-27

Files generated:

- `scripts/map_functional_residues_mafft.py`
- `results/residue_mapping/functional_residue_mapping_mafft.tsv`
- `notes/residue_mapping/functional_residue_mapping_note.md`

Purpose:

Functional residues discussed in the original paper were mapped across O67940_AQUAE, 2Q6O, and 1RQP using the MAFFT alignment. This step moves the analysis from global similarity to local functional determinants, which is necessary because enzyme specificity depends on active-site and binding-pocket residues rather than global fold similarity alone.

## Step 7 — Functional-residue mapping interpretation

Date: 2026-05-27

Main finding:

MAFFT-based residue mapping reproduced the key original-paper mapping of O67940_AQUAE Val67 and Gly127 to specificity-related positions in the reference enzymes. The mapping aligned O67940 Val67 with 1RQP Thr75 and the downloaded 2Q6O residue 70, which appears as Thr70 in the coordinate file. It also aligned O67940 Gly127 with 2Q6O Gly131 and 1RQP Ser158.

Caution:

Three source-residue checks were flagged. The 2Q6O Tyr70 warning is likely explained by the Tyr70Thr mutation noted in the original paper, but 2Q6O Arg250 and Glu252 mapped to Leu250 and Gln252 in the downloaded structure file and require further checking before claiming complete reproduction of Table 2.

## Step 7 — Direct verification of flagged 2Q6O residues

Date: 2026-05-27

Purpose:

The MAFFT-based residue mapping flagged several 2Q6O positions where the expected amino acid from the original paper did not match the downloaded 2Q6O chain A structure. Direct PDB inspection confirmed that the downloaded 2Q6O chain A contains THR70, GLY131, LEU250, and GLN252. The THR70 result is consistent with the Tyr70Thr mutation noted in the original paper. The GLY131 mapping supports the key O67940 Gly127 result. The LEU250 and GLN252 findings remain unresolved and will be treated as a residue-numbering/construct/alignment caution rather than ignored.

## Step 7B — Focused functional-residue summary

Date: 2026-05-27

Files generated:

- `scripts/create_focused_residue_mapping_summary.py`
- `results/residue_mapping/focused_functional_residue_summary.tsv`
- `notes/residue_mapping/focused_residue_summary_note.md`

Purpose:

A focused residue-mapping summary was created from the full MAFFT-based mapping table. The focused table highlights the key Val67/Gly127 mappings in O67940_AQUAE and preserves the important caution that some C-terminal 2Q6O residues listed in the original paper do not match the current downloaded coordinate file directly.

## Step 7B — Focused residue-mapping interpretation

Date: 2026-05-27

Main finding:

The focused residue summary highlights the most biologically important mappings. O67940_AQUAE Val67 maps to the Tyr/Thr specificity-related position, and O67940_AQUAE Gly127 maps to the Gly/Ser specificity-related position. The Gly127 mapping aligns with 2Q6O Gly131 rather than 1RQP Ser158, supporting the original paper's cautious non-fluorinase-specific interpretation. Two C-terminal positions, 2Q6O Arg250 and Glu252, remain discrepant in the current downloaded coordinate file and will be treated as limitations.

## Step 8 — Report figure generation

Date: 2026-05-27

Files generated:

- `scripts/create_report_figures.py`
- `figures/report/figure1_workflow_evidence_chain.png`
- `figures/report/figure1_workflow_evidence_chain.pdf`
- `figures/report/figure2_alphafold_plddt_by_residue.png`
- `figures/report/figure2_alphafold_plddt_by_residue.pdf`
- `figures/report/figure3_tmalign_structural_similarity.png`
- `figures/report/figure3_tmalign_structural_similarity.pdf`
- `notes/figure_generation_note.md`

Purpose:

Figures were generated from reproducible outputs to support the final report. The figures summarize the evidence-chain workflow, AlphaFold local confidence across residues, and TM-align structural similarity results.

## Step 8B — Focused residue-mapping figure generation

Date: 2026-05-27

Files generated:

- `scripts/create_figure4_focused_residue_mapping.py`
- `figures/report/figure4_focused_residue_mapping.png`
- `figures/report/figure4_focused_residue_mapping.pdf`
- `notes/residue_mapping/figure4_focused_residue_mapping_note.md`

Purpose:

A focused residue-mapping figure was generated to visually summarize the two specificity-related aligned sites that are central to the functional interpretation of O67940_AQUAE relative to 2Q6O and 1RQP.

## Step 9 — Evidence integration

Date: 2026-05-28
Files generated:

- `scripts/create_evidence_integration_table.py`
- `scripts/create_evidence_integration_table_short.py`
- `results/evidence_integration/evidence_integration_table.tsv`
- `results/evidence_integration/evidence_integration_table_short.tsv`
- `notes/evidence_integration/evidence_integration_note.md`

Purpose:

The main evidence layers were integrated into a structured table separating observations, supported interpretations, unsupported claims, and limitations. This helps prevent overclaiming and prepares the workflow for conversion into the final report.

## Scope and limitations note

Date: 2026-05-28

A workflow scope and limitations note was added to clarify that the project is a bounded computational re-analysis. It does not include biochemical validation, full homolog phylogenetic reconstruction, or complete reproduction of every historical database/tool step from the original ten-step workflow. The final interpretation should therefore be presented as computational support for a cautious halogenase-related hypothesis, not as experimental proof of exact substrate specificity.

## Step 10 — Report planning

Date: 2026-05-28

Files generated:

- `report/planning/report_claim_control_sheet.md`
- `report/planning/figure_captions.md`

Purpose:

The workflow is now being converted into the final report. A claim-control sheet was created to prevent overclaiming and to separate supported claims, cautious interpretations, avoided claims, and limitations. Figure captions were drafted to connect the generated figures to the final report narrative.

## Project front-door documentation cleanup

Date: 2026-05-28

Files cleaned or confirmed:

- `README.md`
- `REPRODUCIBILITY.md`
- `report/planning/reproduction_modernization_scope_matrix.md`

Purpose:

The project-level documentation was reorganized after confusion during editing. The README now acts as the short project overview, `REPRODUCIBILITY.md` acts as the detailed reproduction guide, and the reproduction/modernization matrix defines what was reproduced, modernized, or not reproduced from the original workflow.

## Results and Discussion control checklist

Date: 2026-05-28

Files generated:

- `report/planning/results_discussion_control_checklist.md`

Purpose:

A control checklist was added to ensure that the final Results and Discussion sections are organized around biological/computational questions rather than scripts. This incorporates the earlier critical review that Results should include provenance, domain annotation, structural comparison, residue mapping, annotation-transfer interpretation, and reproducibility audit, while the Discussion should emphasize supported conclusions, uncertainties, modernization gains, reproducibility problems, and the importance of transparent workflows.

## Results and Discussion control checklist

Date: 2026-05-28

Files generated:

- `report/planning/results_discussion_control_checklist.md`

Purpose:

A control checklist was added to ensure that the final Results and Discussion sections are organized around biological/computational questions rather than scripts. This incorporates the earlier critical review that Results should include provenance, domain annotation, structural comparison, residue mapping, annotation-transfer interpretation, and reproducibility audit, while the Discussion should emphasize supported conclusions, uncertainties, modernization gains, reproducibility problems, and the importance of transparent workflows.

## Draft Materials and Methods section

Date: 2026-05-28

Files updated:

- `report/draft_sections/02_materials_methods.md`

Purpose:

The Materials and Methods section was expanded from a placeholder into a structured report draft. It describes the source article, query protein, data sources, reproducibility organization, UniProt/InterPro/Pfam analysis, AlphaFoldDB confidence analysis, reference structure retrieval, chain extraction, TM-align structural comparison, MAFFT alignment, functional-residue mapping, evidence integration, and figure generation.

## Methods citation update

Date: 2026-05-28

Files updated:

- `report/draft_sections/02_materials_methods.md`
- `report/draft_sections/05_references.md`

Purpose:

Citation placeholders were added to the Materials and Methods draft for the original paper, databases, and tools used in the workflow. A first reference list was created for the report draft.

## Revised Results section with evidence anchoring

Date: 2026-05-28

Files updated:

- `report/draft_sections/03_results.md`

Purpose:

The Results section was revised to keep the seven-subsection structure while anchoring each major result to a compact table, figure, or generated output file. This makes the section more transparent, reproducible, and easier to evaluate.

## Methods reference patch

Date: 2026-05-28

Files updated:

- `report/draft_sections/02_materials_methods.md`
- `report/draft_sections/05_references.md`

Purpose:

The preferred Materials and Methods draft was kept, and tool/database citations were added at first mention. The References section was updated with the original paper and the main database/tool references used in the workflow.

## Methods citation cleanup

Date: 2026-05-28

Files updated:

- `report/draft_sections/02_materials_methods.md`

Purpose:

A duplicated AlphaFoldDB/AlphaFold citation sentence was removed after the Methods reference patch.

## Draft Discussion section

Date: 2026-05-28

Files updated:

- `report/draft_sections/04_discussion.md`
- `report/draft_sections/05_references.md`

Purpose:

The Discussion section was drafted around biological support, remaining uncertainty, modernization gains, reproducibility problems, and the importance of transparent computational workflows. Additional conceptual references were added on enzyme superfamily functional diversity, annotation error, and annotation propagation.

## Expanded Introduction references

Date: 2026-05-28

Files updated:

- `report/draft_sections/01_introduction.md`
- `report/draft_sections/05_references.md`

Purpose:

The Introduction was expanded with stronger external referencing around protein function prediction, annotation-transfer risk, enzyme-superfamily functional diversity, annotation-error propagation, modern protein resources, and reproducibility/auditability. The final finding was intentionally not stated in the Introduction.

## Final report draft assembly

Date: 2026-05-28

Files updated:

- `report/draft_sections/03_results.md`
- `report/final_report_draft.md`

Purpose:

The draft report sections were assembled into a single Markdown report draft. A small Results table header was corrected, and cleaner spacing was added between major report sections.

## Word-ready report draft

Date: 2026-05-28

Files generated:

- `report/final_report_word_ready.md`
- `report/final_report_word_ready.docx`

Purpose:

A Word-editable report draft was generated from the assembled Markdown report. Figure image links were inserted into the Word-ready Markdown for figures 2, 3, and 4 before conversion with Pandoc.

## 2026-07-01 — Version freeze before publication upgrade

### What was done
Tagged the current repository state as `v0.1-course-report-state` and prepared a new publication-upgrade branch for broader homolog, phylogenetic, residue-conservation, active-site, ligand-pocket, and interface analyses.

### Why it was done
The current report represents the completed report-level reproducible re-analysis. Before adding the publication-upgrade analyses, the original state was preserved so that the evidence chain remains transparent.

### Input files/sources
Current repository state, including `data/`, `scripts/`, `results/`, `figures/`, `metadata/`, `notes/`, `report/`, `README.md`, `REPRODUCIBILITY.md`, and `environment.yml`.

### Command or script used
`git tag v0.1-course-report-state`
`git switch -c publication-upgrade-homolog-active-site`

### Output files generated
No new biological output files. A Git version tag and publication-upgrade branch were created.

### Main result
The original course/report-level project state is preserved as `v0.1-course-report-state`.

### Interpretation
This separates the original reproducible report from the publication-upgrade extension.

### Limitation/caution
This is version-control provenance only. It does not add biological evidence and does not support any new functional claim about O67940_AQUAE.

### Next step
Create the publication-upgrade module structure and begin the homolog-search evidence layer.


## 2026-07-01 — Version freeze before publication upgrade

### What was done
Prepared the current repository state for tagging as `v0.1-course-report-state` and for branching into `publication-upgrade-homolog-active-site`.

### Why it was done
The current report represents the completed course/report-level reproducible re-analysis. Before adding the publication-upgrade module — homolog search, broader MSA, phylogenetic analysis, residue conservation, active-site structural mapping, SAM/ligand pocket context, and interface context — the current state is being frozen as a permanent checkpoint. This keeps the original report state separate from the publication extension.

### Input files/sources
Current repository state, including:
- `data/`
- `scripts/`
- `results/`
- `figures/`
- `metadata/`
- `notes/`
- `report/`
- `README.md`
- `REPRODUCIBILITY.md`
- `environment.yml`

### Commands used
```bash
git status --short --branch
git add metadata/version_history.tsv notes/workflow_log.md
git commit -m "Document v0.1 course-report state before publication upgrade"
git tag -a v0.1-course-report-state -m "Course report state before homolog and active-site publication upgrade"
git push origin main
git push origin v0.1-course-report-state
git switch -c publication-upgrade-homolog-active-site
git push -u origin publication-upgrade-homolog-active-site
```

### Commit hash at time of freeze
To be filled after tagging using:
```bash
git rev-parse v0.1-course-report-state
```

### Output files generated
No new biological output files.

Infrastructure/provenance outputs:
- `metadata/version_history.tsv`
- updated `notes/workflow_log.md`
- Git tag: `v0.1-course-report-state`
- Git branch: `publication-upgrade-homolog-active-site`

### Main result
The original course/report-level project state will be preserved as `v0.1-course-report-state`, while new publication-upgrade analyses will be developed on a separate branch.

### Interpretation
This separates the original reproducible report from the publication-upgrade extension and keeps the project history auditable.

### Limitation/caution
This is version-control and documentation provenance only. It does not add biological evidence and does not support any new functional claim about O67940_AQUAE.

### Verification
- [ ] Tag visible on GitHub tags page
- [ ] Branch visible on GitHub branches page
- [ ] Commit hash recorded in this workflow log

### Next step
Create the publication-upgrade module structure, then begin the homolog-search evidence layer.


### Commit hash recorded after freeze
`a2c52bdeac88ffae28262641682578a029be22b7`


## 2026-07-01 — Cleanup after version-freeze setup

### What was done
Cleaned the repository state after the initial version-freeze setup. The accidental untracked shell artifacts `fi` and `printf` were inspected and removed if confirmed to be non-project files. The empty `metadata/version_history.tsv` file was replaced with a proper version-history table. The accidental local tag `v0.1-report-state` was checked and removed locally if it was not present on GitHub.

### Why it was done
The publication-upgrade branch should start from a clean and interpretable repository state. Accidental shell artifacts and duplicate local tags could confuse the audit trail.

### Input files/sources
- Current Git repository state
- Git tag `v0.1-course-report-state`
- Current branch `publication-upgrade-homolog-active-site`
- `metadata/version_history.tsv`
- `notes/workflow_log.md`

### Commands used
```bash
ls -l fi printf
file fi printf
sed -n '1,20p' fi
sed -n '1,20p' printf
rm -- fi printf
git rev-parse v0.1-course-report-state
git rev-parse HEAD
cat > metadata/version_history.tsv
git ls-remote --tags origin "refs/tags/v0.1-report-state"
git tag -d v0.1-report-state
```

### Output files generated
No biological output files.

Infrastructure/provenance outputs:
- corrected `metadata/version_history.tsv`
- updated `notes/workflow_log.md`
- cleaner Git tag state

### Main result
The repository is cleaner and the version transition from `v0.1-course-report-state` to the publication-upgrade branch is now explicitly documented.

### Interpretation
This improves traceability before starting the next biological evidence layer.

### Limitation/caution
This step does not add homologs, alignments, phylogenetic trees, structural mappings, or any biological evidence.

### Next step
Create the publication-upgrade module folders and begin the homolog-search workflow.


## 2026-07-01 — Created publication-upgrade module scaffold

### What was done
Created the folder scaffold for the publication-upgrade analyses, including homolog context, phylogeny, residue conservation, active-site structural analysis, interface context, publication figures, logs, and basic test infrastructure.

### Why it was done
The next phase of the project adds broader homolog, phylogenetic, residue-conservation, active-site, ligand-pocket, and interface-context analyses. These outputs need to be separated from the original v0.1 workflow so the evidence chain remains clean and traceable.

### Input files/sources
Current Git repository state on the `publication-upgrade-homolog-active-site` branch.

### Commands used
```bash
mkdir -p scripts/05_evolutionary_active_site_context/tests
mkdir -p results/homolog_context
mkdir -p results/phylogeny
mkdir -p results/residue_conservation
mkdir -p results/active_site_structure
mkdir -p results/interface_context
mkdir -p figures/publication
mkdir -p logs/05_evolutionary_active_site_context

for d in scripts/05_evolutionary_active_site_context scripts/05_evolutionary_active_site_context/tests results/homolog_context results/phylogeny results/residue_conservation results/active_site_structure results/interface_context figures/publication logs/05_evolutionary_active_site_context; do touch "$d/.gitkeep"; done
```

### Output files generated
No biological output files.

Infrastructure outputs:
- `scripts/05_evolutionary_active_site_context/.gitkeep`
- `scripts/05_evolutionary_active_site_context/tests/.gitkeep`
- `results/homolog_context/.gitkeep`
- `results/phylogeny/.gitkeep`
- `results/residue_conservation/.gitkeep`
- `results/active_site_structure/.gitkeep`
- `results/interface_context/.gitkeep`
- `figures/publication/.gitkeep`
- `logs/05_evolutionary_active_site_context/.gitkeep`

### Main result
A clean publication-upgrade workspace now exists.

### Interpretation
The new analyses can now be developed as a traceable extension of the original project rather than being mixed into earlier workflow outputs.

### Limitation/caution
This step creates project infrastructure only. It does not generate homologs, alignments, trees, conservation tables, structural mappings, or functional evidence.

### Next step
Identify the existing O67940_AQUAE FASTA input and prepare the first homolog-search step.


## 2026-07-01 — Validated O67940_AQUAE FASTA query input

### What was done
Checked the existing O67940_AQUAE FASTA file before using it as the query for the broader homolog-search module.

### Why it was done
The homolog-search step depends on one exact query sequence. Before running JackHMMER or any other search tool, I needed to confirm that the FASTA file exists, contains one proper sequence record, has the expected length, is tracked by Git, and is already represented in provenance and checksum metadata.

### Input files/sources
- data/O67940_AQUAE.fasta
- metadata/source_provenance.tsv
- metadata/checksums_sha256.txt

### Commands used
```bash
grep "^>" data/O67940_AQUAE.fasta
grep -c "^>" data/O67940_AQUAE.fasta

ls -lh data/O67940_AQUAE.fasta
wc -l data/O67940_AQUAE.fasta
wc -c data/O67940_AQUAE.fasta
head -5 data/O67940_AQUAE.fasta

awk '
  /^>/ {next}
  {
    gsub(/[[:space:]]/, "", $0)
    seq = seq $0
  }
  END {
    print "length=" length(seq)
    print "first20=" substr(seq, 1, 20)
    print "last20=" substr(seq, length(seq)-19, 20)
  }
' data/O67940_AQUAE.fasta

git ls-files data/O67940_AQUAE.fasta
grep -n "O67940_AQUAE.fasta\|O67940" metadata/source_provenance.tsv | head -20 || true
grep -n "data/O67940_AQUAE.fasta\|O67940_AQUAE.fasta" metadata/checksums_sha256.txt || true


### Output files generated

No new biological output files. This was an input-validation step.

### Main result

The query FASTA is present at:

`data/O67940_AQUAE.fasta`

The FASTA contains one record:

`tr|O67940|O67940_AQUAE Uncharacterized protein OS=Aquifex aeolicus (strain VF5) OX=224324 GN=aq_2196 PE=3 SV=1`

The sequence length is 251 amino acids.

First 20 residues:

`MAIVLLTDFGTKDGFVGAVK`

Last 20 residues:

`DNAREKFNLKEGEKIKFFII`

The file is tracked by Git. It is also already present in `metadata/source_provenance.tsv` and `metadata/checksums_sha256.txt`.

Checksum recorded:

`6efb6e2e79d1f1df42de3a00281800ed88ee046c2928820c6401d8ca27ce5eb4  data/O67940_AQUAE.fasta`

### Interpretation

`data/O67940_AQUAE.fasta` is suitable to use as the official query input for the homolog-search module.

### Limitation / caution

This step only validates the query input. It does not recover homologs, build an alignment, infer phylogeny, test residue conservation, or support any new functional claim about `O67940_AQUAE`.

### Next step

Install HMMER/JackHMMER inside the `methods_bioinfo` Conda environment so the broader homolog search can be run reproducibly.

## 2026-07-01 — Installed HMMER for homolog search

I installed HMMER inside the methods_bioinfo Conda environment because JackHMMER was missing.

Checked result:

- jackhmmer path: /home/abane_ashu/miniconda3/envs/methods_bioinfo/bin/jackhmmer
- HMMER version: 3.4
- MAFFT version: 7.525

Files updated:

- environment.yml
- metadata/environment_before_hmmer_install.yml

Interpretation:

The environment is ready for the first homolog-search run.

Caution:

This does not add biological evidence. No homologs have been searched yet.

Next:

Choose the search database, record it properly, then run JackHMMER.

## 2026-07-04 — Downloaded Swiss-Prot for first homolog-search pass

I downloaded UniProtKB/Swiss-Prot as the first local database for the publication-upgrade homolog search.

Why this database:

Swiss-Prot is curated and manageable. It is a good first controlled pass before using broader but noisier databases.

Source:

https://ftp.uniprot.org/pub/databases/uniprot/current_release/knowledgebase/complete/uniprot_sprot.fasta.gz

Local files:

- data/databases/uniprot_sprot_2026-07-04/uniprot_sprot.fasta.gz
- data/databases/uniprot_sprot_2026-07-04/uniprot_sprot.fasta

Checks:

- download completed
- gzip integrity check passed
- uncompressed FASTA created
- sequence count: 575503
- first headers inspected
- O67940 was not found inside Swiss-Prot, which is expected because the query protein is unreviewed/TrEMBL
- checksums added to metadata/checksums_sha256.txt
- source recorded in metadata/source_provenance.tsv

Interpretation:

The project now has a local curated protein database for the first JackHMMER search.

Caution:

Swiss-Prot is not the full homolog universe. It is curated but incomplete for this question. Results from this database are a first controlled pass, not the final evolutionary answer.

Next:

Run JackHMMER using data/O67940_AQUAE.fasta as query against the local Swiss-Prot FASTA.

## 2026-07-04 — Ran first JackHMMER search against Swiss-Prot

I ran JackHMMER using `data/O67940_AQUAE.fasta` as the query against the local Swiss-Prot database.

Main settings:

- database: `data/databases/uniprot_sprot_2026-07-04/uniprot_sprot.fasta`
- tool: HMMER 3.4 / JackHMMER
- iterations: 5
- E-value threshold: 1e-5
- CPU: 4

Output files:

- `results/homolog_context/O67940_vs_swissprot_jackhmmer_N5.out`
- `results/homolog_context/O67940_vs_swissprot_jackhmmer_N5.tblout`
- `results/homolog_context/O67940_vs_swissprot_jackhmmer_N5.domtblout`
- `results/homolog_context/O67940_vs_swissprot_jackhmmer_N5.sto`
- `results/homolog_context/O67940_vs_swissprot_jackhmmer_N5.parsed_hits.tsv`
- `logs/05_evolutionary_active_site_context/O67940_vs_swissprot_jackhmmer_N5.log`

Main result:

JackHMMER found 11 non-comment Swiss-Prot sequence hits.

The hits include proteins annotated as:

- `(R)-S-adenosyl-L-methionine hydrolase`
- `Fluorinase`
- `Adenosyl-chloride synthase / SalL`

Interpretation:

This supports that O67940_AQUAE sits in a reviewed Swiss-Prot neighborhood related to SAM-dependent halogenase/SAM-hydrolase/fluorinase-chlorinase-like proteins.

Caution:

This is a first controlled pass against Swiss-Prot only. It is useful, but it is not the full homolog universe. The hit list does not prove enzyme activity or substrate specificity.

Next:

Inspect the domain-level output and then decide how to curate the first homolog set for alignment and residue comparison.

## 2026-07-04 — Inspected JackHMMER domain-level hits

I inspected the JackHMMER domain-level output from the Swiss-Prot search.

Main result:

The Swiss-Prot hits show two patterns.

Most SAM hydrolase / SalL-like hits appear as one broad domain-level match across most of the O67940 query.

The fluorinase hits appear as two domain-level matches, roughly splitting the query into an N-terminal region and a larger C-terminal region.

Output file:

- `results/homolog_context/O67940_vs_swissprot_jackhmmer_N5.domain_summary.tsv`

Interpretation:

The Swiss-Prot hit set is relevant, but not uniform. The one-domain SAM hydrolase / SalL-like hits and the split-domain fluorinase hits should be kept separate during curation instead of being treated as identical evidence.

Caution:

This does not prove function or substrate specificity. It only shows how the reviewed Swiss-Prot hits align at the domain level.

Next:

Create a first curation table for the 11 Swiss-Prot hits, keeping annotation type and domain-pattern differences visible.

## 2026-07-04 — Made first Swiss-Prot hit curation table

I made a first curation table for the 11 Swiss-Prot JackHMMER hits.

Why:

The hit list is useful, but the hits are not all the same. SAM hydrolase-like and SalL-like hits mostly behaved as one broad domain match, while the fluorinase hits were split into two domain matches. I wanted that difference visible before building an alignment.

Output:

- `results/homolog_context/O67940_vs_swissprot_jackhmmer_N5.initial_curation.tsv`

Main result:

All 11 Swiss-Prot hits were kept at this stage, but labelled by annotation group and domain pattern.

Interpretation:

This gives a cleaner starting point for the first homolog set. It avoids cherry-picking only the hits that support one story.

Caution:

This is still first-pass curation. It does not prove function, and it is not the final homolog set.

Next:

Use the curated Swiss-Prot hit list to prepare a small reviewed-reference FASTA for alignment with O67940, 2Q6O, and 1RQP.

## 2026-07-04 — Cleaned metadata tables

I checked the metadata files before continuing with homolog curation.

Main issue:

`metadata/source_provenance.tsv` was not consistently tab-separated. Most older rows were being read as one field instead of six.

Fix:

- backed up the old provenance and checksum files
- rebuilt `source_provenance.tsv` as a proper six-column TSV
- deduplicated checksum paths
- added `metadata/README.md`

Interpretation:

The metadata layer is cleaner before the next biological curation step.

Caution:

This was metadata cleanup, not new biological evidence.

Next:

Continue with the first Swiss-Prot hit curation table.

## 2026-07-04 — Made first Swiss-Prot hit curation table

I made a first curation table for the 11 reviewed Swiss-Prot JackHMMER hits.

Main point:

The hit list was kept whole, but the hits were labelled by annotation group and domain pattern.

This keeps the curation honest before alignment. It avoids keeping only the hits that support one interpretation.

Output:

- `results/homolog_context/O67940_vs_swissprot_jackhmmer_N5.initial_curation.tsv`
- `results/homolog_context/README.md`

Caution:

This is first-pass curation only. It does not prove O67940 function or substrate specificity.

Next:

Prepare a reviewed-reference FASTA for alignment.

## 2026-07-04 — Built reviewed-reference FASTA for alignment

I built a small reviewed/reference FASTA for the next MAFFT alignment.

Input:

- existing O67940 / 2Q6O / 1RQP reference FASTA
- initial Swiss-Prot hit curation table
- local Swiss-Prot FASTA database

Output:

- `results/homolog_context/O67940_reviewed_swissprot_reference_set.fasta`

Main result:

The FASTA contains 14 sequences: O67940, 2Q6O chain A, 1RQP chain A, and the 11 curated Swiss-Prot hits.

Caution:

This is a controlled reviewed-reference alignment set, not the final broad homolog universe.

Next:

Run MAFFT on this reviewed-reference FASTA.

## 2026-07-04 — Ran MAFFT on reviewed-reference FASTA

I aligned the 14-sequence reviewed/reference FASTA with MAFFT.

Input:

- `results/homolog_context/O67940_reviewed_swissprot_reference_set.fasta`

Output:

- `results/sequence_alignment/O67940_reviewed_swissprot_reference_set_mafft_alignment.fasta`

Check:

The alignment contains 14 records, and all aligned sequences have length 329.

Interpretation:

This gives a controlled reviewed-reference alignment for residue-level comparison.

Caution:

This is not a final broad evolutionary alignment. It is a curated reference alignment for the next residue-mapping step.

Next:

Summarize pairwise identity and residue conservation patterns from this alignment.

## 2026-07-04 — Summarized reviewed-reference MAFFT alignment

I summarized pairwise identity between O67940 and the other 13 sequences in the reviewed-reference MAFFT alignment.

Output:

- `results/sequence_alignment/O67940_reviewed_swissprot_alignment_summary.tsv`

Main result:

The highest pairwise identities to O67940 were in the SAM hydrolase group, with RSAMH_METJA at 41.13%.

The chlorinase/fluorinase structural references remained lower and close to each other:

- SALL_SALTO: 28.69%
- 2Q6O_chainA: 28.63%
- 1RQP_chainA: 27.82%

Interpretation:

This supports a broader SAM-related homologous context. It also shows that sequence identity alone does not justify direct substrate-specific transfer from 2Q6O or 1RQP.

Caution:

This is based on the controlled reviewed-reference alignment only. It is not yet a full phylogenetic analysis.

Next:

Map selected functional residues across this reviewed-reference alignment.

## 2026-07-04 — Mapped functional residues across reviewed-reference alignment

I mapped the focal O67940 functional-site positions across the 14-sequence reviewed-reference MAFFT alignment.

Input:

- `results/residue_mapping/functional_residue_mapping_mafft.tsv`
- `results/sequence_alignment/O67940_reviewed_swissprot_reference_set_mafft_alignment.fasta`

Output:

- `results/residue_conservation/O67940_reviewed_reference_functional_residue_mapping_long.tsv`
- `results/residue_conservation/O67940_reviewed_reference_functional_residue_matrix.tsv`

Main result:

The mapping covered 11 O67940 positions across 14 sequences.

The strongest specificity-relevant pattern is at O67940 G127. This position matches 2Q6O, SalL, and the SAM hydrolase-like hits, while 1RQP and the fluorinase hits mostly carry S.

Interpretation:

This supports a cautious residue-level signal away from a direct fluorinase-specific interpretation.

Caution:

The active-site pattern is still mixed. This does not prove O67940 function or substrate specificity.

Next:

Create a compact residue-pattern summary for reporting.

## 2026-07-04 — Summarized reviewed-reference residue patterns

I summarized the reviewed-reference functional residue matrix into a compact report-friendly table.

Output:

- `results/residue_conservation/O67940_reviewed_reference_residue_pattern_summary.tsv`

Main result:

The clearest specificity-relevant signal is at O67940 G127. O67940 matches 2Q6O, SalL, and the SAM hydrolase-major pattern at this position, while 1RQP and the fluorinase-major pattern carry S.

Interpretation:

This supports a cautious residue-level signal away from a direct fluorinase-specific interpretation.

Caution:

The active-site pattern is still mixed across other positions. This evidence is supportive, not definitive.

Next:

Use the reviewed-reference alignment and residue-pattern summary to prepare a short report-ready interpretation section.

## 2026-07-04 — Wrote residue interpretation note

I wrote a short Markdown interpretation of the reviewed-reference residue mapping.

Output:

- `results/residue_conservation/O67940_reviewed_reference_residue_interpretation.md`

Main point:

The G127 pattern is the strongest specificity-relevant signal. O67940 matches 2Q6O, SalL, and the SAM hydrolase-major pattern at this site, while 1RQP and the fluorinase-major pattern carry S.

Caution:

The broader active-site pattern remains mixed. This supports a cautious interpretation but does not prove chlorinase activity or substrate specificity.

Next:

Use this interpretation to guide the next decision: either broader homolog search or a first phylogeny from the reviewed-reference alignment.

## 2026-07-04 — Prepared phylogeny-safe reviewed-reference alignment

I created a cleaned-label version of the 14-sequence reviewed-reference MAFFT alignment for tree building.

Input:

- `results/sequence_alignment/O67940_reviewed_swissprot_reference_set_mafft_alignment.fasta`

Outputs:

- `results/phylogeny/O67940_reviewed_swissprot_reference_set_phylogeny_input.fasta`
- `results/phylogeny/O67940_reviewed_swissprot_reference_set_label_map.tsv`

Why:

The original alignment headers contain spaces, pipes, and metadata fields. These are useful for interpretation, but they can make Newick tree labels messy. The cleaned FASTA keeps simple labels, while the label map preserves the full metadata.

Caution:

This prepares a small reviewed-reference tree input. It is not a final broad evolutionary dataset.

Next:

Check available tree-building tools and run a first reviewed-reference phylogeny.

## 2026-07-04 — Installed FastTree for reviewed-reference phylogeny

I checked for available tree-building tools and none were present in the active environment.

I installed FastTree through Conda/Bioconda for the first reviewed-reference context tree.

Why FastTree:

This next tree uses only the small 14-sequence reviewed-reference alignment. The goal is to inspect broad placement in this curated set, not to claim a final phylogenetic reconstruction.

Caution:

FastTree output will be treated as a first contextual tree. A broader or publication-final phylogeny may require a larger curated homolog set and a more formal tree workflow.

Next:

Run FastTree on the cleaned-label reviewed-reference alignment.

## 2026-07-30 — Wrote reviewed-reference phylogeny interpretation

I wrote a short interpretation note for the first reviewed-reference FastTree result.

Output:

- `results/phylogeny/O67940_reviewed_reference_phylogeny_interpretation.md`

Main point:

O67940_AQUAE groups closest to RSAMH_METJA in the small reviewed-reference tree. 2Q6O/SALL_SALTO and 1RQP/FLA_STRCT form close reference pairs.

Interpretation:

The tree is consistent with the pairwise identity and residue-pattern layers. It supports broad SAM-related placement and does not support direct fluorinase-specific annotation.

Caution:

This is a small reviewed-reference context tree only. It is not a final broad phylogenetic reconstruction.

Next:

Decide whether to expand to a broader homolog search for a larger curated phylogeny.

## 2026-08-07 — Surveyed broader UniProtKB Pfam candidate space

I queried UniProtKB for non-fragment proteins carrying both PF01887 and PF20257.

Output:

- `results/homolog_context/O67940_uniprot_pfam_broader_candidate_space_survey.tsv`

Main result:

The initial length-filtered query returned 4432 candidates: 11 reviewed and 4421 unreviewed. Tightening the length range did little to reduce the set.

The fluorinase and chlorinase protein-name counts were almost identical, suggesting extensive label overlap. These names will not be used as independent functional classes.

Caution:

This is a Pfam-constrained candidate survey, not a final homolog set or functional classification.

Next:

Measure overlap among the protein-name queries before downloading broader metadata.

## 2026-08-07 — Measured UniProtKB protein-name query overlap

I compared accession sets returned by the fluorinase, chlorinase, and hydrolase protein-name queries within the broader PF01887/PF20257 candidate space.

Main result:

The fluorinase and chlorinase result sets were almost completely overlapping: 2017 entries occurred in both sets, leaving only 16 fluorinase-only and 15 chlorinase-only entries.

The hydrolase set was much more distinct, with 112 of 113 entries unique to that query.

Interpretation:

Fluorinase and chlorinase protein-name searches cannot be used as independent functional classes here. Broader homolog selection will therefore rely on sequence evidence rather than these annotation names.

Next:

Download the complete PF01887/PF20257 candidate metadata and sequences, then rank candidates by direct similarity to O67940.

## 2026-08-07 — Broader UniProtKB candidate set and PHMMER ranking

Downloaded and validated the 4432-sequence PF01887/PF20257 UniProtKB candidate set, then ranked it against O67940 with PHMMER.

PHMMER returned 4432 hits (4431 non-self). Diagnostic checks recovered all 11 reviewed anchors and showed that neither a strict coverage cutoff nor a simple top-N ranking is appropriate.

Details:
- `results/homolog_context/O67940_broader_homolog_strategy.md`
- `results/homolog_context/broader_phmmer/O67940_broader_phmmer_interpretation.md`

Next: inspect taxonomic outliers and redundancy before broader phylogenetic sampling.

## 2026-08-07 — Audited non-prokaryotic broader-homolog candidates

Ten PF01887/PF20257 candidates fell outside Bacteria and Archaea: four Entamoeba, four Geodia barretti, and two ciliates.

All are unreviewed and inferred from homology, but several show strong PHMMER similarity to O67940. They will not be removed before redundancy analysis.

Detailed audit:

- `results/homolog_context/O67940_non_prokaryotic_candidate_taxonomic_audit.md`

## 2026-08-09 — Broader-candidate redundancy sensitivity analysis

MMseqs2 clustering was compared at 95%, 90%, 80%, and 70% identity with 80% bidirectional coverage.

The 90% threshold was retained for redundancy pruning: it produced 2858 clusters while keeping O67940 and all reviewed anchors in distinct clusters. Lower thresholds began merging reviewed-reference diversity.

Details:

- `results/homolog_context/redundancy_mmseqs/O67940_mmseqs_redundancy_interpretation.md`

## 2026-08-25 — Remaining execution plan reviewed and frozen

The publication-upgrade roadmap was revised after an independent methodological review.

Key clarifications concern DALI ordering, neutral cluster-representative selection, full-set analysis before additional sampling, separation of global and tree-aware residue analysis, and avoiding method additions without a defined scientific question.

Canonical plan:

- `docs/publication_upgrade_remaining_execution_plan.md`

Review record:

- `docs/review_notes/2026-08-25_execution_plan_independent_review.md`

## 2026-08-26 — Structural representation strategy refined

Structural analysis was separated into three evidence levels: protomer tertiary structure, local ligand/pocket structure, and biological-assembly/interface structure.

The existing chain-A TM-align results remain valid for protomer-level comparison. Later interface interpretation will use verified experimental biological assemblies, and reference protomer equivalence will be checked before treating any chain as representative.

The O67940 AlphaFold monomer is not treated as evidence of its biological oligomeric state.

Details:

- `results/active_site_structure/README.md`
- `docs/upgrade_decisions.md`
- `docs/publication_upgrade_remaining_execution_plan.md`

## 2026-08-26 — O67940 DALI query validated

The AlphaFoldDB v6 PDB was validated as the O67940 protomer-level DALI query.

Chain A contains 251 residues, matches the project FASTA exactly, and is numbered continuously from 1 to 251. An independent sequence extraction reproduced the exact match.

This validates query identity and integrity, not experimental structure or oligomeric state.

Output:

- `results/active_site_structure/dali_structural_neighbors/O67940_dali_query_validation.tsv`

## 2026-08-26 — O67940 DALI query validated

The AlphaFoldDB v6 PDB was validated as the protomer-level DALI query.

Chain A contains 251 residues, is numbered continuously from 1 to 251, and matches the canonical O67940 project FASTA exactly. A separate sequence extraction independently reproduced the exact match.

This validates query identity and integrity, not experimental structure or oligomeric state.

Output:

- `results/active_site_structure/dali_structural_neighbors/O67940_dali_query_validation.tsv`

## 2026-08-26 — DALI search strategy frozen

The DALI structural-neighbour search was defined before inspecting results.

The validated O67940 protomer will be searched against both the full experimental PDB and PDB25. The two views are complementary: full PDB preserves exact structural neighbours, while PDB25 reduces sequence redundancy.

2Q6O and 1RQP remain predefined historical references and will be evaluated separately rather than counted as independent discoveries.

Strategy:

- `results/active_site_structure/dali_structural_neighbors/O67940_dali_search_strategy.md`

## 2026-10-15 — Post-2008 O67940 annotation audit frozen

A documented multi-source audit recovered no direct experimental biochemical characterization of O67940 / aq_2196 or a sequence-identical alias within the sources searched.

The evidence includes identifier-expanded Europe PMC searches, current UniProt and RefSeq annotation, UniParc exact-sequence aliases, RCSB accession and 100%-identity sequence searches, and all 102 archived UniSave entry versions.

The sequence remained at UniProt sequence version 1, while family-level annotation changed substantially over time. No archived UniProt version contained a FUNCTION comment.

Reproduction:

- `scripts/05_evolutionary_active_site_context/run_O67940_post2008_annotation_audit.py`
- `scripts/05_evolutionary_active_site_context/audit_unisave_annotation_history.py`

Interpretation:

- `results/post2008_annotation_audit/O67940_post2008_audit_interpretation.md`

## 2026-11-06 — O58212 functional anchor audited and classified

The reviewed candidate O58212 / PH0463 was audited against primary biochemical, isotope-labelling, structural, sequence-identity, and homolog-mutagenesis evidence.

Direct evidence on the exact O58212/PH0463 sequence supports SAM hydroxide adenosyltransferase / SAM-hydrolysing activity. The candidate was therefore classified as `direct_functional_anchor`.

Mechanistic evidence was kept evidence-calibrated: the PH0463 structure supports the Asp68-Arg75-His127 / ordered-water network, while mutagenesis of corresponding residues was performed in a Salinispora arenicola homolog rather than directly in O58212.

The functional-anchor evidence tables, evidence-to-file provenance links, validator, raw-source provenance, checksums, environment snapshot, and candidate-level interpretation were updated.

Interpretation:

- `results/functional_anchor_audit/O58212_anchor_interpretation.md`

Evidence tables:

- `results/functional_anchor_audit/parsed/functional_anchor_evidence.tsv`
- `results/functional_anchor_audit/parsed/functional_anchor_evidence_files.tsv`

Validator:

- `scripts/05_evolutionary_active_site_context/validate_functional_anchor_evidence.py`

## 2026-11-10 — A4X3Q0 / SalL audited as direct functional anchor

A4X3Q0 / SalL was audited against current and historical sequence records, the primary biochemical study, and the wild-type experimental structure.

Current A4X3Q0, historical ABP53500.1, and the wild-type 2Q6I polymer were confirmed to be sequence-identical at all 283 residues. The primary study cloned `salL` directly from *Salinispora tropica* CNB-440 genomic DNA and removed the N-terminal His8 tag before biochemical analysis.

Direct assays showed SAM-dependent halogenation with chloride, bromide and iodide. Fluoride was deliberately tested but no fluoride-dependent halogenase activity was detected under the reported assay conditions.

A4X3Q0 was therefore classified as `direct_functional_anchor` for SalL-like non-fluorinating halogenase chemistry.

The structural audit also corrected the historical reference distinction: 2Q6I and 2Q6K are wild-type SalL structures, whereas 2Q6O is Y70T and 2Q6L is Y70T/G131S. Mutant-specific specificity analysis remains deferred to the later conditional pocket-analysis stage.

Interpretation:

- `results/functional_anchor_audit/A4X3Q0_anchor_interpretation.md`

Evidence records:

- `FAE0009` — direct chloride-dependent biochemical activity
- `FAE0010` — Cl/Br/I substrate specificity and deliberate negative fluoride test
- `FAE0011` — exact-sequence wild-type 2Q6I structural anchor

## 2026-11-11 — Q70GK9 / fluorinase audited as direct functional anchor

Q70GK9 / FDAS was audited against the historical `AJ581748` `fla` record, primary biochemical evidence, and the experimental 1RQP structure.

Current Q70GK9, the historical `AJ581748` `fla` CDS translation, and the deposited 1RQP polymer were confirmed to be sequence-identical at all 299 residues.

Direct biochemical evidence showed formation of 5'-fluoro-5'-deoxyadenosine from SAM and fluoride by recombinant wild-type FDAS. The final recombinant tag/terminal state could not be reconstructed explicitly from the audited methods and is therefore retained as `construct_state = unclear`, without weakening the resolved biological candidate identity.

Q70GK9 was classified as `direct_functional_anchor` for SAM-dependent fluorinase chemistry.

Interpretation:

- `results/functional_anchor_audit/Q70GK9_anchor_interpretation.md`

Evidence records:

- `FAE0012` — direct wild-type fluorination activity
- `FAE0013` — exact-sequence experimental 1RQP structural anchor

With O58212, A4X3Q0 and Q70GK9 now classified as direct functional anchors, the minimum experimentally grounded HAT/SAM-hydrolysing, SalL-like non-fluorinating halogenase, and fluorinase classes required by the prospective analysis contract are represented. Additional anchor audits are not pursued by default unless a later analysis exposes a specific unresolved ambiguity.

## 2026-11-11 — Final reviewed evolutionary reference set frozen

The primary biological reference set for the final O67940 evolutionary analysis was frozen before generation of the final MAFFT alignment or IQ-TREE topology.

The selection rule uses O67940 plus the complete reviewed subset of the previously frozen UniProt operational candidate universe defined by PF01887 + PF20257, `fragment:false`, and protein length 200–350 aa. The frozen universe contains 4,432 proteins, of which exactly 11 are reviewed; all 11 are retained.

The resulting primary set contains 12 biological taxa:

- 1 query: O67940
- 3 direct experimental landmarks: O58212, A4X3Q0 and Q70GK9
- 8 additional reviewed evolutionary-context proteins

Sequence-integrity checks confirmed that all 12 biological sequences are unique, use standard amino-acid characters, and are consistent across the relevant frozen sequence sources. The three direct functional anchors also match their independently audited current sequences exactly.

PDB-derived 1RQP and 2Q6O sequences are not treated as additional phylogenetic taxa. 1RQP represents the Q70GK9 biological protein, while 2Q6O is the SalL Y70T mutant rather than an independent wild-type biological sequence.

Reviewed database labels remain contextual annotations unless supported by the separate functional-anchor audit. The primary tree will therefore be interpreted as evolutionary evidence and not as direct biochemical validation.

Decision record:

- `docs/final_reference_set_decision_2026-11-11.md`
- `results/phylogeny/O67940_final_reviewed_reference_set_decision.tsv`

No final alignment or phylogenetic topology was generated before this reference-set freeze.

## 2026-11-11 — Canonical 12-sequence evolutionary input built and validated

The frozen 12-taxon reference-set decision was implemented as a reproducible sequence-construction step.

A dedicated builder script now generates the canonical phylogenetic input from frozen sources:

- O67940 from `data/O67940_AQUAE.fasta`
- the 11 reviewed references from `data/databases/O67940_uniprot_pfam_candidates/candidate_sequences.fasta`

The builder takes taxon membership and order directly from the previously frozen decision table rather than from a hard-coded biological class list.

Outputs:

- `results/phylogeny/O67940_final_reviewed_reference_set.fasta`
- `results/phylogeny/O67940_final_reviewed_reference_set_qc.tsv`

Builder:

- `scripts/05_evolutionary_active_site_context/build_final_reviewed_reference_set.py`

The canonical FASTA contains exactly 12 accession-only records, one per biological taxon, with no PDB-derived duplicate or mutant taxa and no functional labels embedded in the FASTA headers.

Mechanical QC confirmed:

- 12 expected taxa and 12 unique accessions
- no exact duplicate biological sequences
- standard amino-acid characters only
- O67940 exact agreement with the frozen candidate-universe sequence
- all 11 reviewed references exact agreement with the frozen Swiss-Prot 2026-07-04 snapshot
- FASTA taxon order matching the frozen decision table

The builder was rerun and produced byte-identical FASTA and QC outputs, confirming deterministic reconstruction.

Current output SHA256 values:

- FASTA: `7ced3945ae2d6c334c7dd6d92b4127dc8b1133d7ad3afb22710ca859af57583f`
- QC table: `2066a86ec7c80439fd2ad267ec1d275984d81be4ffeb02b449f4e004ab54e23c`
- builder script: `220283c6e138dc7fb38d7f8ff0db742d0630edcc437e3bc68a4ea0332a5ddd30`

This step establishes the exact biological sequences entering the final evolutionary analysis. It does not provide evidence about O67940 evolutionary placement, biochemical activity or substrate specificity.

No final MAFFT alignment or IQ-TREE analysis has yet been generated from this canonical input.

## 2026-11-11 — Primary MAFFT alignment strategy frozen before final alignment

The alignment strategy for the final 12-taxon reviewed-reference evolutionary analysis was frozen before generation of the final alignment or IQ-TREE topology.

Based on the canonical sequence architecture and the corrected 12-taxon exploratory gap diagnostic, MAFFT G-INS-i was selected as the primary alignment strategy. The proteins are broadly coextensive in length and show extensive global alignment occupancy, with localized indel-rich regions rather than a pattern dominated by isolated homologous blocks.

Primary MAFFT design:

- MAFFT 7.525
- G-INS-i: `--globalpair --maxiterate 1000`
- deterministic iterative refinement: `--threadit 0`
- primary alignment analysed untrimmed

E-INS-i is predefined as an alignment-method sensitivity analysis because several taxa contain localized longer gap runs and the family has a multi-domain context. L-INS-i is not retained as a default sensitivity because the observed architecture does not best match a single conserved domain with long unrelated flanking regions.

Decision record:

- `docs/final_alignment_strategy_decision_2026-11-11.md`

No final MAFFT alignment or IQ-TREE topology had been generated when this decision was frozen.

## 2026-11-12 — Final G-INS-i mechanistic landmark mapping generated and reproducibility-checked

The prospectively selected primary G-INS-i strategy was executed on the frozen 12-sequence biological reference set using MAFFT 7.525.

The recorded command used `--globalpair --maxiterate 1000 --thread -1 --threadit 0`. The preserved stderr record is byte-identical to the original MAFFT `.log`.

Primary alignment:

- `results/phylogeny/O67940_final_reviewed_reference_set_ginsi.fasta`

The alignment contains 12 taxa and 329 final alignment columns.

A seven-row mechanistic-landmark registry was built from the separately audited O58212, A4X3Q0 and Q70GK9 experimental anchors:

- `results/residue_mapping/O67940_final_mechanistic_landmark_registry.tsv`

A deterministic mapper then projected each anchor residue through the frozen G-INS-i alignment:

- `scripts/05_evolutionary_active_site_context/map_final_mechanistic_landmarks.py`
- `results/residue_mapping/O67940_final_mechanistic_landmark_mapping_long.tsv`

Key O67940 correspondences were:

- O58212 D68 → O67940 D69
- O58212 R75 → O67940 R76
- O58212 H127 → O67940 H126
- SalL Y70 / FDAS T75 column → O67940 V67
- SalL G131 / FDAS S158 column → O67940 G127

The output contains 84 rows (7 landmarks × 12 taxa), all seven anchor self-mappings were validated, and every focal column had 12/12 occupancy.

The MAFFT alignment was regenerated independently from the frozen input and was byte-identical to the primary alignment. The mechanistic mapper was also rerun and regenerated a byte-identical mapping table.

Interpretation:

The result establishes reproducible sequence-level positional correspondence to experimentally grounded landmarks. The D69/R76/H126 correspondence introduces a HAT-like mechanistic context, while V67/G127 does not support direct transfer of FDAS-like specificity. These observations do not establish HAT activity, halogenase activity or substrate specificity.

Detailed interpretation:

- `results/residue_mapping/O67940_final_mechanistic_landmark_interpretation.md`

Next:

Freeze this evidence layer and then perform the prospectively defined E-INS-i alignment-method sensitivity analysis before treating the positional mapping as alignment-strategy robust.

## 2026-11-12 — E-INS-i alignment-method sensitivity criteria frozen

Before generating the E-INS-i alignment, I froze the analysis criteria for the predefined alignment-method sensitivity test.

The sensitivity analysis will use the same canonical 12-sequence input, the same seven mechanistic landmarks, no trimming, and MAFFT 7.525 with `--genafpair --maxiterate 1000 --thread -1 --threadit 0`.

The primary robustness criterion is whether all seven experimentally anchored positions map to the same O67940 residue identity and residue number as in the frozen primary G-INS-i analysis. Absolute alignment-column numbers are not required to remain identical.

Secondary comparisons will evaluate mapping stability across all 84 landmark-by-taxon correspondences and changes in focal-column occupancy.

Any disagreement between G-INS-i and E-INS-i will be retained as alignment-method sensitivity rather than resolved by selecting the alignment that gives the preferred biological interpretation.

Decision record:

- `docs/final_alignment_sensitivity_decision_2026-11-12.md`

No E-INS-i alignment had been generated when these criteria were frozen.

Next:

Freeze this decision record in Git, then generate the predefined E-INS-i sensitivity alignment.

## 2026-11-12 — Mechanistic-landmark mapper parameterized before E-INS-i execution

Before generating or inspecting the E-INS-i sensitivity alignment, the existing mechanistic-landmark mapper was generalized to accept explicit alignment and output paths.

The previous mapper hard-coded the primary G-INS-i alignment and mapping-table paths. The mapping algorithm itself was not changed.

New command-line options:

- `--alignment`
- `--output`

The frozen mechanistic-landmark registry, audited functional-anchor evidence table, 12-taxon validation, seven-landmark requirement, anchor-residue validation, residue-to-column and column-to-residue logic, output schema, and interpretation boundary remain unchanged.

The default paths remain the existing primary G-INS-i alignment and primary mapping table, preserving backwards compatibility.

Regression testing confirmed that both the default invocation and an explicit-path invocation using the frozen G-INS-i alignment reproduced the previously frozen 84-row primary mapping table byte-for-byte.

This refactor therefore changes the mapper interface only. It was completed before generation of the E-INS-i alignment so that the same mapping implementation can be used for both alignment strategies.

Next:

Freeze this mapper-interface change, then generate the prospectively defined E-INS-i alignment.

## 2026-11-13 — E-INS-i mechanistic-landmark sensitivity analysis completed

The prospectively defined E-INS-i alignment-method sensitivity analysis was completed using the same frozen 12-sequence input and the same seven experimentally grounded mechanistic landmarks as the primary G-INS-i analysis.

E-INS-i execution:

- MAFFT 7.525
- `--genafpair --maxiterate 1000 --thread -1 --threadit 0`
- output: `results/phylogeny/O67940_final_reviewed_reference_set_einsi.fasta`
- alignment SHA256: `f6df74873c0649dae339e194461f99335847835981d74bc34c1785f22afa6d9a`

Structural QC confirmed:

- 12/12 expected taxa retained
- canonical taxon order retained
- one shared alignment width
- removal of alignment gaps exactly reconstructed all 12 frozen source sequences

An independent MAFFT rerun produced a byte-identical E-INS-i alignment.

The E-INS-i alignment width was 333 columns versus 329 for the primary G-INS-i alignment.

A global residue-column diagnostic compared 3,325 ungapped residue positions and found 960 positions with changed absolute alignment-column placement. O67940 had 73/251 residues with changed column placement. This diagnostic establishes that the alternative strategy changed global alignment geometry; it was not part of the predefined primary robustness criterion.

The diagnostic was preserved reproducibly as:

- `scripts/05_evolutionary_active_site_context/compare_alignment_residue_columns.py`
- `results/phylogeny/O67940_final_ginsi_vs_einsi_residue_column_shift_summary.tsv`

The same frozen mapper and landmark registry were then applied to the E-INS-i alignment.

Primary sensitivity result:

- 7/7 O67940 mechanistic-landmark correspondences unchanged
- D69, R76, H126, V67 and G127 mappings retained
- all focal occupancies remained 12/12
- focal absolute alignment columns were also unchanged

Secondary 12-taxon result:

- 84/84 landmark-by-sequence residue correspondences unchanged
- 0 changed correspondences

The complete E-INS-i mapping table is byte-identical to the frozen G-INS-i mapping table.

E-INS-i mapping SHA256:

`ddc62b066e4abf6a122cb0c4fe02b9cb3296748091f6f50cef3bce43fe017992`

Comparison-table SHA256:

`396530b1b75fb96f78a026518e13b5c9a77cefe09fbde12ab8bbadc86d716635`

Sensitivity-summary SHA256:

`4104f7d202d203a2ddb3810e0a4d7cf8b019bc33c09ec5a9598dc5952ccb8d3e`

Comparator-script SHA256:

`37b8e34a02950ad037dcf543b5abb55b3e5f9441638f7d16e2be88c0e414b494`

The E-INS-i mapping, comparison table and sensitivity summary were independently regenerated and reproduced byte-for-byte.

Interpretation:

The experimentally anchored O67940 positional correspondences are robust to the prospectively specified G-INS-i versus E-INS-i alignment-method sensitivity test. This does not establish biochemical function, substrate specificity, equivalent three-dimensional geometry or robustness to every possible alignment method.

Detailed interpretation:

- `results/residue_mapping/O67940_final_mechanistic_landmark_alignment_sensitivity_interpretation.md`

The comparator implementation was written after generation of the E-INS-i alignment, but the sensitivity criteria had already been frozen and committed before E-INS-i execution. The primary mapping result is additionally validated independently by the byte-identical full G-INS-i and E-INS-i mapping tables.

Next:

Freeze this sensitivity evidence layer. The next independent mechanistic evidence layer should address three-dimensional structural correspondence rather than introducing additional alignment strategies by default.

## 2026-11-17 — DALI pre-execution reference audit updated

The prospectively frozen 2026-08-26 O67940 DALI structural-neighbour search design was reviewed before DALI execution.

The original query, full-PDB search, PDB25 search, interpretation rules and search scope remain unchanged.

Independent functional-anchor work completed after the original strategy was frozen established additional experimentally grounded structural references. The predefined reference-audit set now distinguishes:

- 2Q6O — historical SalL Y70T mutant reference;
- 1RQP — wild-type FDAS historical and functional reference;
- 2Q6I — wild-type SalL functional reference;
- 2WR8 — PH0463/O58212 SAM hydroxide adenosyltransferase mechanistic reference.

These structures were defined before inspection of DALI search results and will not be counted as independent DALI discoveries.

The full-PDB and PDB25 raw results will be preserved before curation or biological interpretation.

Addendum:

- `results/active_site_structure/dali_structural_neighbors/O67940_dali_preexecution_addendum_2026-11-17.md`

The original frozen DALI strategy remains unchanged.

Next:

Freeze this pre-execution addendum, then execute the predefined full-PDB and PDB25 DALI searches using the validated AlphaFoldDB v6 O67940 query.

## 2026-11-18 — Raw DALI structural-neighbour results preserved

The prospectively defined O67940 DALI structural-neighbour search was executed using:

- query: `data/alphafold/AF-O67940-F1-model_v6.pdb`
- query SHA256: `0bda0c9e85d92c562f1f82445d8c9e528b6cdc72499d5cbf9812960fddc6fa64`
- DALI query identifier: `s001A`
- query chain: A
- query length: 251 residues
- repository commit at retrieval: `b7c7ea8f9218d202d2b1ffcf6bbf74d644f1ebc1`
- retrieval time: `2026-11-18T12:34:35+01:00`

A single DALI server submission returned four database views:

- full PDB;
- PDB25;
- PDB50;
- PDB90.

The prospectively defined inferential views remain full PDB and PDB25.

PDB50 and PDB90 were generated automatically by the same server job and are preserved as auxiliary raw outputs. Their availability does not change the predefined analysis design.

The server also supplied a tabular DALI output.

All raw server files were downloaded before biological inspection or interpretation because the server reported that results would be deleted after one week.

Raw directory:

- `results/active_site_structure/dali_structural_neighbors/raw/dali_server_2026-11-18_s001A/`

Retrieval manifest:

- `results/active_site_structure/dali_structural_neighbors/raw/dali_server_2026-11-18_s001A/O67940_dali_server_retrieval_manifest.tsv`

Pre-submission manifest:

- `results/active_site_structure/dali_structural_neighbors/raw/dali_server_2026-11-18_s001A/O67940_dali_presubmission_manifest.txt`

The pre-submission manifest was created before DALI execution and is preserved verbatim. Its `PENDING` job/result fields and `PRE_SUBMISSION` status record the state at that time and were not retrospectively rewritten after the server result became available.

Raw bundle checksum manifest:

- `results/active_site_structure/dali_structural_neighbors/raw/dali_server_2026-11-18_s001A/O67940_dali_raw_checksums.sha256`

No DALI hit was promoted, biologically curated or interpreted before preservation of the raw result bundle.

Next:

Freeze the raw DALI acquisition layer, then inspect and validate the machine-readable DALI output schema before deriving any biological interpretation.

## 2026-11-25 — DALI structural-neighbour parsing layer validated

The frozen DALI raw acquisition layer at commit `2fff61f69120e738f7ba06bad2fa324db1079dc2` was parsed using:

- `scripts/05_evolutionary_active_site_context/parse_dali_structural_neighbors.py`

The parser first revalidated the 11 frozen raw DALI artifacts against:

- `results/active_site_structure/dali_structural_neighbors/raw/dali_server_2026-11-18_s001A/O67940_dali_raw_checksums.sha256`

The parser contract had been prospectively tested before generation of derived tables:

- full-PDB TSV records: 2406
- full-PDB TXT records: 2406
- full-PDB TSV/TXT rank-order mismatches: 0
- PDB25 records: 639
- PDB50 records: 859
- PDB90 records: 1062
- all four rankings contiguous

Derived inferential tables emitted:

- `results/active_site_structure/dali_structural_neighbors/parsed/O67940_dali_full_pdb_matches.tsv`
- `results/active_site_structure/dali_structural_neighbors/parsed/O67940_dali_pdb25_matches.tsv`

Validation output:

- `results/active_site_structure/dali_structural_neighbors/parsed/O67940_dali_parser_validation.tsv`

The full-PDB derived table preserves all 17 raw DALI TSV fields while adding deterministic fields including rank, PDB ID, chain ID, query length and query coverage.

`query_coverage` is a derived quantity calculated as:

`aligned_length / 251`

and is not a DALI-reported field.

PDB ID and chain ID are deterministic decompositions of the DALI subject identifier; the original subject identifier is retained.

Terminal whitespace in derived `description` fields is stripped during parsing. This normalizes fixed-width padding present in the DALI summary text without altering the substantive description text. Frozen raw DALI files remain byte-for-byte unchanged.

PDB50 and PDB90 were validated for record count and rank continuity but were not emitted as inferential tables because they are auxiliary server-generated views rather than prospectively defined primary analyses.

No biological hit selection, functional interpretation, or promotion of new anchors was performed during this parsing step.

No new external source was added to `metadata/source_provenance.tsv` because these outputs are deterministic derivatives of the already-provenanced frozen DALI acquisition.

Next:

Freeze the parser/normalization layer, then perform the predefined structural-neighbourhood analysis using full PDB and PDB25, beginning with the four predefined reference structures and a nonredundant audit of the high-ranking neighbourhood.

## 2026-11-25 — DALI predefined calibration-reference audit

The frozen DALI parsing/normalization layer at commit `280ad6293972a5db59df03864882376e3890d73e` was queried for four prospectively defined experimental calibration structures:

- 2Q6I — WT SalL
- 2Q6O — SalL Y70T historical mutant
- 1RQP — WT FDAS
- 2WR8 — PH0463 / HAT-related structure

Extraction was performed with:

- `scripts/05_evolutionary_active_site_context/extract_dali_calibration_references.py`

Inputs:

- `results/active_site_structure/dali_structural_neighbors/parsed/O67940_dali_full_pdb_matches.tsv`
- `results/active_site_structure/dali_structural_neighbors/parsed/O67940_dali_pdb25_matches.tsv`

The extractor verifies the frozen SHA-256 hashes and cardinalities of both parsed input tables before analysis.

Observed full-PDB results:

- 2Q6I chain A: rank 12, Z=28.9, RMSD=2.1 Å, aligned length=250/251 query residues, query coverage=0.996016, sequence identity=28%.
- 2WR8 chain A: rank 17, Z=28.8, RMSD=2.0 Å, aligned length=246/251 query residues, query coverage=0.980080, sequence identity=38%.
- 2Q6O chains A/B: ranks 25/26, Z=28.5, RMSD=2.1 Å, aligned length=250/251 query residues, query coverage=0.996016, sequence identity=28%.
- 1RQP chains B/A/C: ranks 54/56/66, Z=27.1/27.1/27.0, RMSD=2.0/2.0/2.1 Å, aligned length=250/248/248 residues, query coverage=0.996016/0.988048/0.988048, sequence identity=27%.

Thus all four prospectively defined calibration PDB entries were independently recovered within the top 66 of the 2406 full-PDB DALI matches.

None of the four exact PDB IDs appeared in the PDB25 result. This is recorded only as an observation. No claim is made at this stage about which PDB25 representatives, if any, correspond to these structures.

Validation semantics explicitly distinguish computational invariants from scientific observations:

- input checksums, input cardinalities, predefined reference count, view representation, and output-row accounting are PASS/FAIL invariants;
- the number of calibration structures recovered in full PDB and PDB25 are recorded as OBSERVED values with no prespecified expected biological outcome.

Supported claim:

The independent full-PDB DALI search recovered all four prospectively defined experimental calibration structures among the top 66 structural matches to the O67940 AlphaFold model, with Z-scores of 27.0–28.9 and near-complete query coverage.

Limitations:

DALI Z-score measures structural similarity and is not a biochemical or substrate-specificity score. Recovery of SalL, FDAS and PH0463-related experimental structures does not establish that O67940 performs chlorination, fluorination, HAT activity, or any particular substrate chemistry. Exact absence from PDB25 cannot by itself identify the representative structure selected by the reduced database.

No new external provenance source was added because this layer is a deterministic analysis of already-provenanced frozen DALI results.

Next:

Freeze this calibration-reference layer, then characterize the DALI score landscape and define the high-ranking nonredundant structural neighborhood without functional cherry-picking.

## 2026-11-26 — DALI score-landscape and discontinuity audit

Starting from the frozen DALI calibration-reference layer at commit `99c8e5462de94b7a3d38d2bc836b4959e034ecde`, the ranked DALI score distributions were examined before biological annotation review of the broader structural neighborhood.

Inputs:

- `results/active_site_structure/dali_structural_neighbors/parsed/O67940_dali_full_pdb_matches.tsv`
- `results/active_site_structure/dali_structural_neighbors/parsed/O67940_dali_pdb25_matches.tsv`

Analysis script:

- `scripts/05_evolutionary_active_site_context/summarize_dali_score_landscape.py`

The script verifies the frozen SHA-256 hashes and expected cardinalities of both parsed inputs, checks contiguous ranks and non-increasing Z-score ordering, calculates every adjacent Z-score difference, and defines the empirical high-similarity regime as the entries preceding the largest adjacent Z-score drop in each retained database view.

The boundary rule was not prospectively specified before the DALI search. It was selected after a read-only numerical score-landscape audit revealed a very large discontinuity, but before biological annotation review of the resulting neighborhood. This distinction is retained to avoid retrospectively presenting an exploratory boundary rule as preregistered.

Observed score landscape:

Full-PDB view:
- 2406 ranked matches.
- Largest adjacent Z-score drop: rank 93 to rank 94.
- Z-score changes from 23.0 to 8.0.
- Drop magnitude: 15.0.
- Median positive adjacent gap among the first 100 ranks: 0.1.
- Largest-to-median early positive-gap ratio: 150.0.
- Empirical high-similarity regime: ranks 1–93.

PDB25 view:
- 639 ranked matches.
- Largest adjacent Z-score drop: rank 3 to rank 4.
- Z-score changes from 23.0 to 7.0.
- Drop magnitude: 16.0.
- Median positive adjacent gap among the first 100 ranks: 0.1.
- Largest-to-median early positive-gap ratio: 160.0.
- Empirical high-similarity regime: ranks 1–3.

The two retained DALI database views therefore converge on a sharp separation between a high-Z structural-neighbor regime and the lower-scoring tail. In both views the high-Z regime ends at Z=23.0, although this observed value is not treated as a universal DALI significance threshold.

Implementation note:

The first implementation of the permanent score-landscape script failed while writing the adjacent-gap table because of incorrect tuple indexing. The failed run occurred before this layer was frozen. Its partial derived outputs were deleted, the indexing error was corrected, and all outputs were regenerated from the unchanged frozen inputs. The corrected script was then compiled successfully.

Before freezing, the script was further hardened by:
- rounding derived floating-point summaries deterministically to remove binary representation artifacts;
- adding explicit refusal to overwrite existing canonical score-landscape outputs;
- regenerating all canonical outputs from scratch;
- confirming that a second run into the populated canonical directory fails intentionally;
- independently reproducing all three output tables byte-for-byte in `/tmp/O67940_dali_landscape_recheck`.

Outputs:

- `results/active_site_structure/dali_structural_neighbors/score_landscape/O67940_dali_score_landscape_summary.tsv`
- `results/active_site_structure/dali_structural_neighbors/score_landscape/O67940_dali_adjacent_z_gaps.tsv`
- `results/active_site_structure/dali_structural_neighbors/score_landscape/O67940_dali_high_z_cluster.tsv`

Supported claim:

For the O67940 DALI query, both the full-PDB and redundancy-reduced PDB25 views contain a pronounced empirical discontinuity separating a high-Z structural-neighbor regime from the lower-scoring tail. The full-PDB boundary occurs between ranks 93 and 94 (Z=23.0 to 8.0), whereas the PDB25 boundary occurs between ranks 3 and 4 (Z=23.0 to 7.0).

Limitations:

The largest-adjacent-drop rule is an empirical, query-specific boundary identified from this DALI score distribution; it is not a general DALI significance threshold. Z-score discontinuity identifies structural-neighborhood structure but does not establish biochemical function, orthology, substrate specificity, catalytic mechanism, or evolutionary relationship. The PDB25 view is a redundancy-reduced view of the same structural search context and should not be described as a statistically independent experiment.

No new external provenance source was added because this layer is a deterministic analysis of already-provenanced frozen DALI results.

Next:

Freeze the numerical score-landscape layer before inspecting the biological identities and experimental evidence associated with the high-Z structural neighborhood.

## 2026-11-26 — DALI high-Z PDB-level redundancy registry

The frozen DALI score-landscape layer at commit `921acb79dc7e5ccb08ca8c02274b5ca1e4c57f40` was collapsed from chain-level DALI hits to unique PDB entries before biological annotation review.

Input:

- `results/active_site_structure/dali_structural_neighbors/score_landscape/O67940_dali_high_z_cluster.tsv`

Input SHA-256:

- `90fe7b463846841a5b1d7a3294a1543d54e1a6688f719e76d62467a7deff329e`

Analysis script:

- `scripts/05_evolutionary_active_site_context/collapse_dali_high_z_pdb_registry.py`

The script verifies the frozen high-Z input checksum and chain-hit cardinalities, collapses chain-level hits by PDB identifier, retains the full and PDB25 rankings and structural metrics, and records observations separately from validation invariants.

Observed reduction:

- Full-PDB high-Z neighborhood: 93 chain-level hits.
- Full-PDB unique PDB entries: 33.
- PDB25 high-Z neighborhood: 3 chain-level hits.
- PDB25 unique PDB entries: 2.
- Union across both views: 33 unique PDB entries.
- Both PDB25 PDB entries are also present in the full-PDB high-Z neighborhood.

The two PDB25 entries are:

- 2C4T: PDB25 rank 1, Z=27.0; full-PDB chains B/C/A at ranks 47/61/65.
- 22UY: PDB25 ranks 2/3, Z=24.0/23.0; full-PDB chains A/B/C at ranks 87/91/93.

All four previously defined calibration PDB entries remain contained in the full-PDB high-Z neighborhood.

Supported claim:

The 93 chain-level full-PDB high-Z DALI matches collapse to 33 unique PDB entries. The redundancy-reduced PDB25 high-Z regime contains three chain hits belonging to two PDB entries, both of which are also represented in the full-PDB high-Z neighborhood.

Limitations:

A unique PDB identifier is not equivalent to a unique biological protein, gene, ortholog, biochemical function, or structural family. Different PDB entries may represent the same protein, variants of the same protein, closely related homologs, different ligand states, or distinct proteins. Biological equivalence and functional interpretation require a separate metadata and literature audit.

No biological annotation or literature evidence was used to define or collapse this layer.

Before freezing, canonical outputs were checked for terminal whitespace, the script was confirmed to refuse silent overwrites, and both output tables were independently regenerated byte-for-byte from the unchanged frozen input.

Next:

Freeze the annotation-neutral PDB-level registry, then begin a separate biological metadata and literature audit of the nonredundant high-Z structural neighborhood.

## 2026-11-26 — RCSB metadata acquisition for DALI high-Z neighborhood

The annotation-neutral DALI PDB registry frozen at commit `411c0e60a0aaf3687e16cc5385d3488a24531396` defined 33 unique PDB entries for external metadata acquisition.

Upstream registry:

- `results/active_site_structure/dali_structural_neighbors/pdb_registry/O67940_dali_high_z_pdb_registry.tsv`
- SHA-256: `127ede4775e0387c33833c799a7e798e361a55264e9eed4016fbb773a96ae35f`

Acquisition strategy:

- `results/active_site_structure/dali_structural_neighbors/biological_metadata/O67940_rcsb_metadata_acquisition_strategy.md`

External source:

- RCSB PDB Data API GraphQL
- endpoint: `https://data.rcsb.org/graphql`
- HTTP method: POST
- server response: HTTP 200
- server date: Thu, 26 Nov 2026 14:36:29 GMT
- content type: application/json

The 33 requested PDB identifiers were generated deterministically from the frozen upstream registry rather than manually entered.

Raw acquisition directory:

- `results/active_site_structure/dali_structural_neighbors/biological_metadata/raw/rcsb_2026-11-26/`

Raw/request artifacts:

- `pdb_ids.txt`
- `query.graphql`
- `request.json`
- `response_headers.txt`
- `response.json`
- `retrieval_manifest.tsv`
- `acquisition_checksums_sha256.txt`

Response accounting:

- requested PDB entries: 33
- returned PDB entries: 33
- missing requested entries: 0
- unexpected returned entries: 0
- returned polymer entities: 33

A read-only metadata-structure audit showed:

- all 33 PDB entries contained exactly one returned polymer entity;
- no returned polymer entity lacked the requested canonical sequence;
- no returned polymer entity lacked a description;
- no returned polymer entity lacked author chain identifiers;
- no returned polymer entity lacked a reference-sequence identifier;
- no returned polymer entity lacked source-organism metadata;
- no returned polymer entity lacked mutation-count metadata;
- all 33 reference-sequence identifier records used UniProt.

These are observations from the retrieved RCSB metadata and are not biological-function validation.

Raw-file policy:

The HTTP headers and JSON response are preserved byte-for-byte. In particular, the retrieved response-header file retains its original CRLF line terminators and must not be normalized.

For final Git whitespace validation, `response_headers.txt` is excluded from `git diff --check` because Git interprets the preserved CRLF carriage returns as trailing whitespace. This raw file is instead integrity-checked directly by its SHA-256 checksum. All project-authored files remain subject to the normal Git whitespace check.

The acquisition checksum manifest verifies the request artifacts, raw HTTP headers, raw JSON response, and retrieval manifest. The raw response SHA-256 is:

`94501c04ab30ccb29a964bd230c2ee557cfa8813ad1af006705203d7bebd5dd7`

Supported claim:

Authoritative RCSB metadata were successfully retrieved for every one of the 33 PDB entries fixed by the upstream DALI neighborhood registry. Each entry returned one polymer entity in this acquisition, and each returned entity carried the requested sequence, chain, mutation, organism, and UniProt-reference metadata needed for the next consolidation layer.

Limitations:

RCSB metadata describe deposited structures and database cross-references. They do not by themselves validate enzyme activity, substrate specificity, catalytic mechanism, orthology, or functional equivalence between structures sharing a reference accession.

Next:

Freeze this raw external acquisition before deriving any PDB-to-UniProt or exact-sequence consolidation table.

## 2026-11-26 — RCSB protein-entity and canonical-sequence consolidation

The frozen RCSB metadata acquisition at commit `1ba4a8b5b020ef1a903dc21505ad2fdcce6a900e` was combined deterministically with the frozen annotation-neutral DALI PDB registry to quantify biological-reference and canonical-sequence redundancy within the high-Z structural neighborhood.

Frozen inputs:

- `results/active_site_structure/dali_structural_neighbors/pdb_registry/O67940_dali_high_z_pdb_registry.tsv`
- SHA-256: `127ede4775e0387c33833c799a7e798e361a55264e9eed4016fbb773a96ae35f`

- `results/active_site_structure/dali_structural_neighbors/biological_metadata/raw/rcsb_2026-11-26/response.json`
- SHA-256: `94501c04ab30ccb29a964bd230c2ee557cfa8813ad1af006705203d7bebd5dd7`

Analysis script:

- `scripts/05_evolutionary_active_site_context/consolidate_rcsb_dali_entities.py`

The script verifies both frozen input hashes, requires the observed one-polymer-entity and one-UniProt-reference state for each of the 33 PDB entries, validates RCSB canonical sequence lengths, joins the RCSB metadata to the frozen DALI registry, and generates three complementary consolidation levels:

1. one row per PDB polymer entity;
2. one row per distinct RCSB canonical-sequence hash;
3. one row per RCSB-linked UniProt accession.

Observed reduction:

- PDB entries: 33
- RCSB polymer entities: 33
- distinct RCSB-linked UniProt accessions: 9
- distinct RCSB canonical-sequence states: 16
- canonical-sequence hashes shared across different UniProt accessions: 0
- distinct UniProt accessions represented in the PDB25 high-Z regime: 2

RCSB mutation-count distribution across the 33 entries:

- 0 mutations: 22 entries
- 1 mutation: 6 entries
- 2 mutations: 2 entries
- 5 mutations: 1 entry
- 6 mutations: 2 entries

The nine RCSB-linked UniProt accessions are:

- Q9WZC8
- O58212
- A0A059WF38
- A4X3Q0
- A0A2T0T269
- Q70GK9
- W0W999
- Q5SLF5
- Q59045

The full-PDB structural neighborhood is therefore substantially redundant at the PDB-entry level. In particular, Q70GK9 accounts for 16 PDB entries and A4X3Q0 for 6.

The PDB25 high-Z representatives correspond to two RCSB-linked UniProt reference accessions:

- 2C4T -> Q70GK9
- 22UY -> Q59045

2C4T and the prospectively defined calibration structure 1RQP both map to Q70GK9 and share the same RCSB canonical-sequence SHA-256:

`54d0045dd302676c073cb3d07cdb84824e42c18f75a883f4ded8c643d64f7492`

This supports treating them as structures associated with the same RCSB-linked reference protein and canonical sequence representation. It does not establish identical ligand, chemical, catalytic, oligomeric, or experimental state.

Canonical-sequence-state definition:

Canonical-sequence states are defined by SHA-256 of the whitespace-normalized, upper-case RCSB `pdbx_seq_one_letter_code_can` field.

This field is a canonical sequence representation and must not be interpreted as a complete description of chemical or experimental sequence state. RCSB mutation-count metadata are therefore retained independently.

A concrete example is Q70GK9 canonical sequence state `SEQSTATE_09`: twelve PDB entries share the same canonical sequence hash while their RCSB mutation-count metadata include both 0 and 6. This demonstrates that canonical-sequence identity alone must not be used to infer identical experimental state.

Validation:

- all 33 PDB entries were recovered from both frozen inputs;
- all 33 had exactly one returned polymer entity;
- all 33 had exactly one RCSB-linked UniProt reference accession;
- all 33 canonical sequence lengths matched the reported RCSB sequence lengths;
- all 33 PDB entries were accounted for by the canonical-sequence-state grouping;
- all 33 PDB entries were accounted for by the UniProt grouping;
- all 16 canonical-sequence-state identifiers were unique;
- all 33 entities received one canonical-sequence-state assignment.

The script refuses to overwrite existing canonical outputs.

All four derived tables were independently regenerated from the unchanged frozen inputs and reproduced byte-for-byte.

Outputs:

- `results/active_site_structure/dali_structural_neighbors/biological_metadata/derived/entity_consolidation/O67940_rcsb_polymer_entity_registry.tsv`
- `results/active_site_structure/dali_structural_neighbors/biological_metadata/derived/entity_consolidation/O67940_rcsb_sequence_state_registry.tsv`
- `results/active_site_structure/dali_structural_neighbors/biological_metadata/derived/entity_consolidation/O67940_rcsb_uniprot_consolidation.tsv`
- `results/active_site_structure/dali_structural_neighbors/biological_metadata/derived/entity_consolidation/O67940_rcsb_entity_consolidation_validation.tsv`

Supported claim:

The empirically defined O67940 high-Z DALI neighborhood contains 33 unique PDB entries but maps through the frozen RCSB metadata to nine UniProt reference accessions and 16 distinct RCSB canonical-sequence representations. Thus, raw PDB-entry counts substantially overstate the number of distinct reference proteins represented in the structural neighborhood.

Limitations:

RCSB UniProt mappings and canonical sequence hashes are metadata-derived consolidation evidence. They do not establish enzyme activity, substrate specificity, catalytic mechanism, orthology, evolutionary relationship, or identical biochemical state. A shared UniProt accession or canonical-sequence hash must not be treated as proof that two PDB structures represent identical experimental states.

No new external provenance source was added because this layer is a deterministic derivation of the already frozen and provenance-registered RCSB acquisition.

Next:

Freeze the entity-consolidation layer, then begin the biological identity and literature audit at the UniProt-reference level rather than auditing all 33 PDB entries independently.

## 2026-11-26 — Raw UniProtKB acquisition for DALI reference-protein audit

The frozen RCSB entity-consolidation layer at commit `fdc6895f666b258b7c97b5dee9e9574fb2c3c8b3` reduced the empirically defined O67940 high-Z DALI neighborhood from 33 PDB entries to nine RCSB-linked UniProt reference accessions.

Frozen upstream table:

`results/active_site_structure/dali_structural_neighbors/biological_metadata/derived/entity_consolidation/O67940_rcsb_uniprot_consolidation.tsv`

Frozen upstream SHA-256:

`619f275436b038ce27d1b4dfece408e21ba5807a77105638786b5be13b42c37f`

The nine UniProt accessions were extracted programmatically from the frozen table rather than manually transcribed:

- Q9WZC8
- O58212
- A0A059WF38
- A4X3Q0
- A0A2T0T269
- Q70GK9
- W0W999
- Q5SLF5
- Q59045

The deterministic accession list is:

`results/active_site_structure/dali_structural_neighbors/biological_metadata/uniprot_audit/raw/uniprot_2026-11-26/accessions.txt`

Its SHA-256 is:

`acd26c1176432fff27a9c78bae908b9972dd5fc1b8f98b812506d523ac4e1e10`

Each accession was retrieved independently from the UniProtKB REST API using:

`https://rest.uniprot.org/uniprotkb/{ACCESSION}.json`

For every request, the raw JSON response body and raw HTTP response headers were preserved independently.

Raw acquisition directory:

`results/active_site_structure/dali_structural_neighbors/biological_metadata/uniprot_audit/raw/uniprot_2026-11-26`

Acquisition observations:

- requested UniProt accessions: 9
- returned UniProt JSON records: 9
- returned raw HTTP-header files: 9
- requested/returned primary-accession matches: 9/9
- final HTTP status: 200 for all 9 records
- final content type: `application/json` for all 9 records
- HTTP response blocks per request: 1 for all 9 records
- UniProt release: `2026_04` for all 9 records
- UniProt release date: `04-November-2026`
- server retrieval times ranged from `Thu, 26 Nov 2026 16:32:49 GMT` to `Thu, 26 Nov 2026 16:32:53 GMT`

The per-accession retrieval metadata, response sizes, JSON SHA-256 values, and raw-header SHA-256 values are recorded in:

`results/active_site_structure/dali_structural_neighbors/biological_metadata/uniprot_audit/raw/uniprot_2026-11-26/retrieval_manifest.tsv`

An internal acquisition checksum manifest covers 20 source/control artifacts:

- `accessions.txt`
- `retrieval_manifest.tsv`
- nine UniProt JSON responses
- nine raw HTTP-header responses

All 20 checksum validations passed.

The acquisition directory contains 21 files in total because the checksum manifest itself is the twenty-first file.

Raw-data policy:

The retrieved JSON responses and HTTP headers are external evidence and must remain byte-identical. They must not be reformatted, reserialized, whitespace-normalized, or manually edited.

Raw HTTP-header files are therefore integrity-checked by SHA-256 rather than modified to satisfy generic source-code whitespace conventions.

Supported claim at this stage:

Current UniProtKB release `2026_04` records were successfully retrieved and provenance-registered for all nine RCSB-linked reference accessions represented in the frozen O67940 high-Z DALI neighborhood.

Not yet supported:

This raw acquisition has not yet been used to infer protein function, catalytic activity, substrate specificity, orthology, biochemical equivalence, or functional equivalence to O67940. Reviewed/unreviewed status, protein names, functional comments, EC assignments, evidence codes, GO terms, and literature references have deliberately not yet been interpreted.

Next:

Freeze the raw UniProt acquisition before deriving any biological annotation or evidence-summary tables.
## 2026-12-15 — DALI-reference UniProt evidence adjudication and functional-anchor closure

### Why this step was needed

The preceding DALI/RCSB consolidation reduced the empirically defined O67940 high-Z structural neighborhood from 33 PDB entries to nine RCSB-linked UniProt reference proteins.

The raw UniProtKB records for those nine proteins had already been frozen, but database names and reviewed status were deliberately not treated as biochemical validation.

The next task was therefore to separate:

- current database annotation;
- experimentally supported biochemical claims;
- deliberately tested negative results;
- literature-derived identity bridges;
- structural-neighborhood membership;
- and interpretation relevant to O67940.

The goal was not to assign O67940 function. The goal was to determine what experimentally supported activities are actually represented inside its modern structural neighborhood.

### Frozen inputs

Primary upstream reference-protein table:

`results/active_site_structure/dali_structural_neighbors/biological_metadata/derived/entity_consolidation/O67940_rcsb_uniprot_consolidation.tsv`

Frozen upstream SHA-256:

`619f275436b038ce27d1b4dfece408e21ba5807a77105638786b5be13b42c37f`

Raw UniProt acquisition:

`results/active_site_structure/dali_structural_neighbors/biological_metadata/uniprot_audit/raw/uniprot_2026-11-26`

UniProt release:

`2026_04`

Reference accessions:

- Q9WZC8
- O58212
- A0A059WF38
- A4X3Q0
- A0A2T0T269
- Q70GK9
- W0W999
- Q5SLF5
- Q59045

### Deterministic UniProt evidence extraction

A permanent parser was created:

`scripts/05_evolutionary_active_site_context/extract_uniprot_reference_evidence.py`

SHA-256:

`8c1226ad37e84f8cc51d703994f362e3184e0c9515e1faab6c6735af2f7ffd9c`

The parser:

- verifies the frozen upstream UniProt-consolidation SHA-256;
- verifies the raw UniProt acquisition checksum targets;
- requires the exact nine-accession input set;
- joins the DALI/RCSB structural context;
- extracts evidence-bearing UniProt comments and catalytic assertions;
- retains evidence code, source, identifier and evidence path;
- flags `ECO:0000269` manual experimental assertions;
- does not assign a biochemical class;
- and refuses to overwrite existing canonical outputs.

Canonical outputs:

`results/active_site_structure/dali_structural_neighbors/biological_metadata/uniprot_audit/derived/reference_evidence/O67940_uniprot_reference_registry.tsv`

SHA-256:

`41cbffc78288df0c856ed7c2fe921608a7452ab13c2295b637d3a217508a3e82`

`results/active_site_structure/dali_structural_neighbors/biological_metadata/uniprot_audit/derived/reference_evidence/O67940_uniprot_reference_evidence_long.tsv`

SHA-256:

`45e1b19eae6dc3f4581229b78fdd2fcfae5356afeca21e12f0e176bdf79ce04f`

`results/active_site_structure/dali_structural_neighbors/biological_metadata/uniprot_audit/derived/reference_evidence/O67940_uniprot_reference_audit_validation.tsv`

SHA-256:

`74d9a8c6bd83563fcaa57c849bfb69de5b59631cec63d0f5ca09e1e62e8bb1cc`

Observed extraction state:

- reference proteins: 9;
- reviewed Swiss-Prot records: 6;
- unreviewed TrEMBL records: 3;
- evidence rows: 77;
- accessions with direct experimental FUNCTION or CATALYTIC ACTIVITY evidence: 6;
- exact duplicate evidence rows: 0;
- raw-versus-derived inconsistencies detected: 0.

The three derived outputs were independently regenerated from the unchanged frozen inputs and reproduced byte-for-byte.

### Important annotation observations

The field-specific audit showed that database labels do not have a uniform evidential meaning.

Examples:

- O58212 has direct experimental support for SAM-hydrolase activity.
- A4X3Q0 / SalL has direct experimental chlorinase evidence.
- Q70GK9 has direct experimental fluorinase evidence and documented chlorinase activity.
- Q9WZC8 carries a predicted enzyme name but no direct experimental functional evidence in the frozen UniProt record.
- A0A059WF38 carries a submitted database label that does not by itself establish the biochemical interpretation associated with the ClA1 structural literature.
- A0A2T0T269 carries a predicted chlorinase/fluorinase-style name but still requires exact primary-literature identity adjudication before being used as a functional anchor.
- W0W999 is experimentally associated with fluorination, chlorination and SAM hydrolysis.
- Q5SLF5 and Q59045 have direct experimental SAM-hydrolase support.

Therefore protein names, EC labels and reviewed status were not converted directly into functional classes.

### Primary-source extension for Q59045, Q5SLF5 and W0W999

The three reviewed DALI-linked candidates Q59045, Q5SLF5 and W0W999 were already present in the frozen reviewed-candidate registry but remained `not_audited`.

Identity bridges were established using the frozen UniProt and RCSB layers:

- Q59045 ↔ MJ1651; DALI-linked PDB entries include 22UY and 2F4N;
- Q5SLF5 ↔ TTHA0338; DALI-linked PDB entry 2CW5;
- W0W999 ↔ SsFlA / flA1; DALI-linked PDB entries 5LMZ and 5B6I.

The exact final recombinant assay constructs were not reconstructed, so the biochemical evidence records retain:

`construct_state = unclear`

Primary experimental source:

Yu et al., 2023, Science, PMID 36996195, DOI 10.1126/science.adf2465.

Frozen local source files:

`results/functional_anchor_audit/raw/shared/PMID36996195/PMID36996195_pubmed.xml`

`results/functional_anchor_audit/raw/shared/PMID36996195/PMID36996195_Yu_2023_Science.pdf`

These files are provenance-registered and checksum-frozen.

### Evidence records FAE0014–FAE0020

Seven evidence records were added to the canonical functional-anchor evidence table.

Q59045 / MJ1651:

- FAE0014: direct SAM-hydrolase activity;
- FAE0015: chlorinase claim contradicted under the reported experimental conditions;
- FAE0016: fluorinase claim contradicted under the reported experimental conditions.

Q5SLF5 / TTHA0338:

- FAE0017: direct SAM-hydrolase activity.

No separate negative chlorinase or fluorinase record was created for Q5SLF5 because the primary article inspected here did not support those negative statements as explicitly as it did for MJ1651.

W0W999 / SsFlA:

- FAE0018: direct fluorinase activity;
- FAE0019: direct chlorinase activity;
- FAE0020: direct SAM-hydrolase activity.

Each new evidence record is linked to:

- the primary Science article;
- the corresponding frozen UniProt identity record;
- and the frozen RCSB identity bridge.

### Candidate-level adjudication

Three candidate-specific interpretation documents were created:

`results/functional_anchor_audit/Q59045_anchor_interpretation.md`

`results/functional_anchor_audit/Q5SLF5_anchor_interpretation.md`

`results/functional_anchor_audit/W0W999_anchor_interpretation.md`

The candidate registry was then updated only after those interpretations were completed.

Final statuses:

- Q59045 → `direct_functional_anchor`
- Q5SLF5 → `direct_functional_anchor`
- W0W999 → `direct_functional_anchor`

The earlier audited anchors remain:

- O58212 → `direct_functional_anchor`
- A4X3Q0 → `direct_functional_anchor`
- Q70GK9 → `direct_functional_anchor`

Other reviewed candidates remain `not_audited`; they were not promoted merely because they occur in the broader sequence-reference set.

### Scientific interpretation

The high-Z O67940 structural neighborhood is not a single biochemical class.

It contains experimentally supported examples of:

- SAM hydrolysis;
- chlorination;
- fluorination;
- and overlapping fluorination/chlorination/hydrolysis in the same protein.

W0W999 is the critical observation because it prevents the neighborhood from being represented honestly as three mutually exclusive biochemical classes.

Q59045 is also particularly informative because it is represented in the redundancy-controlled PDB25 DALI result through 22UY, yet the audited biochemical evidence supports SAM hydrolysis rather than the tested chlorinase or fluorinase alternatives.

Therefore:

> global structural similarity in this family establishes strong structural-family context but is not sufficient to assign a unique nucleophile-dependent biochemical activity.

### Supported claim

The modern O67940 DALI neighborhood contains experimentally characterized proteins spanning SAM-hydrolase, chlorinase, fluorinase and multifunctional catalytic phenotypes.

This materially broadens the biological interpretation beyond the historical two-reference fluorinase-versus-chlorinase comparison.

### What this does not prove

This evidence does not establish:

- that O67940 is a SAM hydrolase;
- that O67940 is a chlorinase;
- that O67940 is a fluorinase;
- that O67940 is multifunctional;
- that a DALI Z-score is a biochemical classifier;
- that proteins sharing the global fold use identical catalytic mechanisms;
- or that the exact physiological substrate or nucleophile preference of O67940 is known.

### Reasoning consequence

The working model was revised from a largely mutually exclusive:

`hydrolase versus chlorinase versus fluorinase`

comparison to:

`shared structural family with different and sometimes overlapping nucleophile-handling catalytic phenotypes`

This change was made after the structural-neighborhood and primary-literature evidence were observed. It was not a prospective assumption.

### Next

The next discriminating analysis is local catalytic architecture rather than further global-fold classification.

Priority comparison:

- O67940 D69 / R76 / H126 versus the experimentally anchored PH0463 D68 / R75 / H127 water-activation network;
- O67940 V67 / G127 versus the corresponding SalL and fluorinase pocket positions;
- local three-dimensional geometry after fixed structural alignment;
- ligand/pocket context where experimentally available.

Predicted proximity will not be equated with hydrogen bonding, and the AlphaFold monomer will not be used to infer oligomeric assembly.

## 2026-12-15 — Experimental coordinate acquisition and pre-geometry structural audit

### Why this step was needed

The preceding DALI and functional-evidence audit showed that global structural similarity does not uniquely discriminate SAM-hydrolase, chlorinase and fluorinase activity within the O67940 structural neighborhood.

The next discriminating analysis therefore concerns local catalytic geometry.

Before calculating any distances, the exact experimental coordinate inputs and the observability of the prospectively mapped mechanistic residues were audited.

No local geometric measurements or functional classification were performed at this stage.

### Structural inputs

The already frozen O67940 structural model remains:

`data/alphafold/AF-O67940-F1-model_v6.pdb`

SHA-256:

`0bda0c9e85d92c562f1f82445d8c9e528b6cdc72499d5cbf9812960fddc6fa64`

The existing experimental FDAS reference remains:

`data/pdb/1RQP.pdb`

The PH0463 and wild-type SalL experimental coordinates were newly retrieved from RCSB PDB in both canonical mmCIF and legacy PDB representations.

New raw files:

`data/pdb/2WR8.cif`

SHA-256:

`94e18f0842eb11ca1c79a1f059df985d35c148bbacf514d512573efd4a7bba9e`

`data/pdb/2WR8.pdb`

SHA-256:

`0d7c09fac5e228373001a1142c35f5f327bdcf454d9c1777c67edc36ceca67b8`

`data/pdb/2Q6I.cif`

SHA-256:

`be9a8458785ce9b4f0b170243cc7bace10e7fb83ddeccf39ac6d82c7c95e5cf4`

`data/pdb/2Q6I.pdb`

SHA-256:

`c4d39b14dfe5d64405dfdda537fb45d70822cc08a6a4e8060202d71df3d7e0a5`

All four files were retrieved directly from RCSB PDB on 2026-12-15, provenance-registered, and checksum-validated before structural interpretation.

### Coordinate-state audit

A read-only PDB-coordinate audit was performed before any geometric measurements.

O67940 AlphaFold model:

- one modeled chain, A;
- 251 modeled residues, positions 1–251;
- no HETATM records;
- V67, D69, R76, H126 and G127 are all present;
- all relevant side-chain heavy atoms are present;
- no alternate conformations were observed at these landmarks.

PH0463 / 2WR8:

- one deposited protein chain, A;
- 258 modeled residues in the legacy PDB coordinate file;
- D68, R75 and H127 are all present with complete relevant side-chain atoms;
- no alternate conformations were observed at these landmarks;
- SAH is present as a non-water ligand.

Wild-type SalL / 2Q6I:

- one deposited protein chain, A;
- 266 modeled residues;
- Y70 and G131 are both present;
- the complete Tyr70 side chain is resolved;
- no alternate conformations were observed at the two landmarks;
- 5CD and L-methionine are present, together with crystallization-associated PEG molecules.

FDAS / 1RQP:

- three modeled protein chains, A, B and C;
- each contains 291 modeled residues, positions 8–298;
- T75 and S158 are present with complete relevant side chains in all three chains;
- no alternate conformations were observed at these landmarks;
- each deposited protein chain has an associated SAM ligand.

### Biological-assembly constraint

The experimental reference proteins are oligomeric and their functional sites cannot automatically be treated as isolated monomeric pockets.

The prospectively selected biological assemblies for later interface-aware analysis are:

- 2WR8 biological assembly 1: C3 homotrimer, author-supported and generated by PISA;
- 2Q6I biological assembly 1: C3 homotrimer, author-supported and generated by PISA/PQS;
- 1RQP biological assembly 1: author-assigned A6 homohexamer.

The alternative 2Q6I A6 software-generated assembly is not selected as the primary biological assembly.

O67940 remains represented only by its validated AlphaFold monomer. No hypothetical O67940 oligomer will be constructed merely to match the oligomeric experimental references.

### Evidence supported at this stage

All prospectively selected mechanistic landmark residues are directly observable in the available coordinate models with the heavy atoms required for quantitative local-geometry analysis.

The experimental references also contain chemically relevant ligand states that can support later ligand-relative geometric measurements.

### What this does not establish

Coordinate availability does not establish:

- identical catalytic mechanisms;
- identical hydrogen-bond networks;
- equivalent side-chain chemistry;
- functional equivalence between O67940 and any experimental reference;
- O67940 oligomeric state;
- O67940 substrate specificity;
- or O67940 biochemical activity.

The O67940 coordinates are predicted rather than experimentally determined, and side-chain-level interpretations will therefore be treated more cautiously than backbone-level geometry.

### Next

Before calculating any distances, define and freeze a prospective local-geometry strategy specifying:

- structural and assembly inputs;
- residue correspondences;
- backbone versus side-chain measurements;
- ligand-relative measurements;
- treatment of symmetry-equivalent experimental active sites;
- comparison rules for chemically non-equivalent residues;
- and interpretation boundaries.

Only after that strategy is frozen will the quantitative geometry implementation begin.

## 2026-12-15 — Prospective local catalytic-geometry strategy frozen

The local catalytic-geometry analysis was prospectively specified before any quantitative local-distance results were calculated.

Frozen strategy:

`results/active_site_structure/local_geometry/O67940_local_geometry_strategy.md`

SHA-256:

`4a7ac066dcc1e3967a7e2484f69977c8c79753d2e6462bf7c3538d3818589d19`

The strategy fixes the following analysis boundaries in advance:

- O67940 D69/R76/H126 versus the experimentally anchored PH0463 D68/R75/H127 network;
- O67940 V67/G127 versus the mapped SalL Y70/G131 and FDAS T75/S158 positions;
- author/PDB residue numbering as the primary experimental landmark key, with mmCIF label numbering retained explicitly;
- whole-chain rather than active-site-guided structural alignment;
- alignment-independent C-alpha, C-beta and functional-group geometry where applicable;
- separate treatment of chemically non-equivalent halogenase-pocket residues;
- biological-assembly-aware analysis of the experimental references;
- retention of all symmetry-equivalent experimental sites rather than selection of the best-matching site;
- O67940 AlphaFold monomer only, with no manufactured oligomeric interface;
- pLDDT plus directed PAE values for confidence calibration of O67940 local and relative geometry;
- experimental resolution, occupancy, B-factor and alternate-conformation state as coordinate-quality context;
- a ligand atom-identity registry to be frozen before ligand-distance calculations;
- systematic projected-reference ligand rules rather than selective post hoc ligand placement;
- and no post hoc composite hydrolase, chlorinase or fluorinase score.

The 1RQP numbering audit confirmed that Thr75 and Ser158 use identical author and label sequence numbering in chains A, B and C.

No geometry result or functional classification was inspected before this strategy was fixed.

The next implementation step is to install and record a structure-parsing library version, build the deterministic geometry workflow, validate the ligand atom registry and structural transformations, and only then calculate the prospectively defined measurements.

## 2026-12-15 — Local-geometry software environment frozen

The quantitative local catalytic-geometry stage uses the existing `methods_bioinfo` conda environment with a newly pinned Gemmi installation.

Verified analysis environment:

- Python: 3.11.15
- Gemmi: 0.7.5
- Gemmi installation route: pip binary wheel only
- TM-align: 20220227
- NumPy: 2.4.6
- pip dependency consistency: `pip check` reported no broken requirements

Gemmi was installed with:

`python -m pip install --only-binary=:all: gemmi==0.7.5`

The installation used the CPython 3.11 Linux binary wheel rather than a local source build.

Frozen environment snapshot:

`metadata/environment_snapshots/methods_bioinfo_local_geometry_2026-12-15.yml`

SHA-256:

`1d619d168fb823904dd452b61c10d213ab231ce848e5420cde4876cdec3aba24`

This environment freeze precedes creation of the local-geometry input registry and all quantitative residue-distance calculations.

`metadata/version_history.tsv` was intentionally not modified because it records project/release milestones rather than individual software-package installations.

## 2026-12-15 — Local catalytic-geometry input registry frozen

The local catalytic-geometry input specification was frozen before any quantitative residue-distance, landmark-specific PAE, RMSD or projected-ligand result was calculated.

Permanent registry builder:

`scripts/05_evolutionary_active_site_context/build_local_geometry_input_registry.py`

SHA-256:

`d1f126e50a8c6bec092201ff638a84dfee3422048af9a79574c37a26514f0562`

Canonical input registry:

`results/active_site_structure/local_geometry/O67940_local_geometry_input_registry.tsv`

SHA-256:

`c03f345b0a5c21a2b78eccac553b0ebd6476ac7673f614e460f2410f993e879f`

Validation table:

`results/active_site_structure/local_geometry/O67940_local_geometry_input_registry_validation.tsv`

SHA-256:

`3448a070c5fac37cf4cb89c2183bca9e86a199e27b046fc5f0d9e03bbc7447d5`

The registry contains 29 records:

- 16 mechanistic-landmark records;
- 11 prospectively selected ligand-atom records;
- 2 AlphaFold confidence-source records.

The landmark layer fixes the prospectively specified O67940, PH0463/2WR8, SalL/2Q6I and FDAS/1RQP residue identities and preserves author/PDB versus mmCIF label numbering explicitly.

The ligand layer fixes the chemically homologous adenosyl 5-prime carbon (`C5'`) as the primary cross-reference where available, with SAH/SAM sulfur, 5CD chlorine and methionine sulfur retained as secondary chemistry-specific references. PEG components in 2Q6I are explicitly excluded from the mechanistic ligand layer.

During implementation, mmCIF serialization quoting was found to be distinct from chemical atom identity. The builder therefore normalizes enclosing CIF quotes so that atom names such as `C5'` are stored as chemical identifiers rather than serialization tokens.

The selected experimental biological assemblies were independently verified from the deposited mmCIF metadata:

- 2WR8 assembly 1: trimeric, author-and-software-defined, operation expression `1,2,3`;
- 2Q6I assembly 1: trimeric, author-and-software-defined, operation expression `1,2,3`; the alternative software-defined hexamer was not selected;
- 1RQP assembly 1: hexameric, author-defined, operation expression `1,2`.

The registry distinguishes the current deposited asymmetric-unit coordinate context from the prospectively selected biological-assembly target. Symmetry-expanded biological-assembly coordinates have not yet been generated.

O67940 remains the validated AlphaFold monomer. No oligomeric state is inferred or constructed for O67940.

The AlphaFold confidence sources are fixed to the canonical model PDB and the unique 251 x 251 predicted-aligned-error JSON. Landmark-specific PAE values were not inspected before this input freeze.

The registry and validation table were regenerated from the permanent builder and reproduced byte-for-byte with identical SHA-256 values.

This checkpoint therefore closes the input-definition stage. Subsequent local-geometry calculations must consume this frozen specification and must not silently alter residue identities, ligand atoms, assembly targets or confidence sources.

## 2026-12-15 — First quantitative D/R/H backbone-geometry layer frozen

The first prospectively specified quantitative local-geometry analysis compared the intrachain C-alpha topology of O67940 D69/R76/H126 with the experimentally determined PH0463/2WR8 D68/R75/H127 positions.

Permanent calculation script:

`scripts/05_evolutionary_active_site_context/calculate_hat_drh_ca_geometry.py`

SHA-256:

`84389aff12c1e4a6505f9d51d93e7521aa6cf75d6a6b51cbbd1b09be296b3fe8`

Derived C-alpha geometry:

`results/active_site_structure/local_geometry/O67940_hat_drh_ca_geometry.tsv`

SHA-256:

`13a326f6952b839595dc2b4cd777500c058f16802b051636fde20ca3564e3517`

AlphaFold confidence table:

`results/active_site_structure/local_geometry/O67940_hat_drh_confidence.tsv`

SHA-256:

`e7bc61cf47bfe5c439da37052f7a8542c69a25c4ce6e9b9fc702f5f9c65a9571`

Validation table:

`results/active_site_structure/local_geometry/O67940_hat_drh_ca_geometry_validation.tsv`

SHA-256:

`479d02605f857415c68ce898a775d574c0a1bde0aa6d7c198449556fd509294a`

Observed C-alpha pairwise distances:

- O67940 D69-R76: 9.4273 A
- PH0463 D68-R75: 9.4227 A
- difference: +0.0046 A

- O67940 D69-H126: 8.9566 A
- PH0463 D68-H127: 8.5524 A
- difference: +0.4042 A

- O67940 R76-H126: 11.0600 A
- PH0463 R75-H127: 11.6346 A
- difference: -0.5746 A

The O67940 mapped D/R/H positions therefore form a C-alpha-level local spatial topology broadly comparable to the experimentally characterized PH0463 D/R/H arrangement.

This result supports local backbone-level structural compatibility only. It does not establish equivalent side-chain interactions, hydrogen bonds, catalytic mechanism, substrate specificity or SAM-hydrolase activity.

O67940 landmark pLDDT values were:

- D69: 95.44
- R76: 94.12
- H126: 96.06

Directed AlphaFold predicted aligned error values among these landmarks were 1-2 A. These values support high model confidence in the local residues and their relative placement, but are not treated as error bars on the measured C-alpha distances or as experimental uncertainty.

The PAE JSON convention was explicitly corrected before freezing: matrix element PAE[i][j] is recorded as expected positional error at residue j when aligned on residue i. The source PAE values are integer-rounded and are retained without artificial decimal precision.

No C-beta, terminal side-chain, ligand-relative, biological-assembly-expanded or functional-classification analysis was included in this layer.

The outputs were regenerated deterministically and reproduced byte-for-byte before freezing.

## 2026-12-16 — HAT D/R/H C-beta side-chain-root geometry frozen

The prospectively specified C-beta geometry layer compared the side-chain-root spacing of O67940 D69/R76/H126 with the experimentally determined PH0463/2WR8 D68/R75/H127 positions.

Permanent calculation script:

`scripts/05_evolutionary_active_site_context/calculate_hat_drh_cb_geometry.py`

SHA-256:

`1e8c86f9039fa375c6830429f66dff8e1ee2946b69cd74e1fc7836bd6d07ef1c`

Derived C-beta geometry:

`results/active_site_structure/local_geometry/O67940_hat_drh_cb_geometry.tsv`

SHA-256:

`49e8953621afefebcfea11817b34452a6f36eb050b11451b54df85d18322c253`

Validation table:

`results/active_site_structure/local_geometry/O67940_hat_drh_cb_geometry_validation.tsv`

SHA-256:

`bae81cdc9081c69958de54f4c60d7e3b28f3feb543245a674b307644ff6aed07`

Observed C-beta pairwise distances:

- O67940 D69-R76: 7.7271 A
- PH0463 D68-R75: 7.9957 A
- difference: -0.2686 A

- O67940 D69-H126: 6.6719 A
- PH0463 D68-H127: 6.2620 A
- difference: +0.4099 A

- O67940 R76-H126: 9.2420 A
- PH0463 R75-H127: 9.6760 A
- difference: -0.4340 A

The mapped O67940 D/R/H residues therefore preserve broadly comparable C-beta-level side-chain-root spacing relative to the experimentally characterized PH0463 positions.

This result complements the previously frozen C-alpha topology result, but C-beta geometry is not treated as side-chain orientation, functional-group interaction geometry, hydrogen-bond evidence, catalytic-mechanism evidence or biochemical-function evidence.

No terminal functional-group distances, centroid geometry, ligand-relative measurements, biological-assembly expansion or functional classification were performed in this layer.

The outputs were regenerated deterministically and reproduced byte-for-byte before freezing.

## 2026-12-16 — HAT D/R/H functional-group geometry frozen

The prospectively specified functional-group geometry layer compared the chemically relevant terminal heavy-atom arrangement of O67940 D69/R76/H126 with PH0463/2WR8 D68/R75/H127.

Permanent calculation script:

`scripts/05_evolutionary_active_site_context/calculate_hat_drh_functional_geometry.py`

SHA-256:

`e7c59f0c94347f3b543d2c120286187f12dcbf32e837fb647685faefcf9adf2a`

Derived functional-group geometry:

`results/active_site_structure/local_geometry/O67940_hat_drh_functional_geometry.tsv`

SHA-256:

`6f7f31e83e2f3798b59e2ce8f26846627e64dd28069f574f9591c508463530ff`

Functional-atom coordinate-quality table:

`results/active_site_structure/local_geometry/O67940_hat_drh_functional_atom_quality.tsv`

SHA-256:

`5d52004f7fc7457f144d03e3e61068723876c75e14debbfae0221de9b26f6514`

Validation table:

`results/active_site_structure/local_geometry/O67940_hat_drh_functional_geometry_validation.tsv`

SHA-256:

`a169131981161fc18ea8ed51cb137fa7d858bc3f91f1fb7bbc52508174502bd0`

Predefined functional groups were:

- Asp: OD1, OD2
- Arg: NE, NH1, NH2
- His: ND1, NE2

Two measurements were made prospectively for each D-R, D-H and R-H pair: the minimum cross-group functional-heavy-atom distance and the distance between unweighted Cartesian functional-group centroids.

Observed minimum distances:

- O67940 D69-R76: OD2-NH2 = 2.6074 A
- PH0463 D68-R75: OD2-NH2 = 2.6776 A
- difference: -0.0702 A

- O67940 D69-H126: OD2-ND1 = 4.8201 A
- PH0463 D68-H127: OD2-ND1 = 4.6006 A
- difference: +0.2195 A

- O67940 R76-H126: NH2-ND1 = 3.0166 A
- PH0463 R75-H127: NH2-ND1 = 2.9509 A
- difference: +0.0657 A

Observed functional-group centroid distances:

- O67940 D-R: 3.4027 A
- PH0463 D-R: 3.4326 A
- difference: -0.0299 A

- O67940 D-H: 6.6089 A
- PH0463 D-H: 6.1362 A
- difference: +0.4727 A

- O67940 R-H: 4.7880 A
- PH0463 R-H: 4.7909 A
- difference: -0.0029 A

Together with the previously frozen C-alpha and C-beta layers, these observations support a predicted O67940 D69/R76/H126 arrangement that is geometrically compatible with the experimentally characterized PH0463 D68/R75/H127 architecture across backbone, side-chain-root and terminal functional-group levels.

This is a structural-compatibility result, not a biochemical-function assignment. The O67940 side-chain coordinates remain predicted. High residue pLDDT does not experimentally validate exact rotamers, protonation states, hydrogen bonds or catalytic chemistry.

The experimental 2WR8 comparison has a reported high-resolution limit of 1.770 A. All selected 2WR8 functional atoms had occupancy 1.00 and no alternate conformations; their B_iso values were retained as coordinate-quality context.

Minimum group distances are used rather than requiring arbitrary correspondence between chemically equivalent atom labels such as Asp OD1/OD2 or Arg NH1/NH2. Functional-group centroids provide a complementary group-level measurement.

No measured N-O or N-N separation was classified as a hydrogen bond, salt bridge or catalytic contact. No ligand-relative geometry, biological-assembly-expanded contact analysis or functional classification was performed.

The outputs were regenerated deterministically and reproduced byte-for-byte before freezing.

## 2026-12-16 — O67940 versus 2WR8 whole-chain global superposition frozen

A fixed whole-chain TM-align superposition was generated to place the canonical O67940 AlphaFold model into the experimental PH0463/2WR8 protomer coordinate frame for visualization and spatial comparison.

Inputs:

- canonical O67940 AlphaFold model:
  `data/alphafold/AF-O67940-F1-model_v6.pdb`
- experimental PH0463 structure:
  `data/pdb/2WR8.pdb`

TM-align version:

`20220412`

Raw TM-align output:

`results/active_site_structure/local_geometry/O67940_vs_2WR8_superposition/O67940_vs_2WR8_tmalign.log`

SHA-256:

`172ec6bacc21b09bb12e808e08737d307370a6b5d57459a4df323bf3d715ca3a`

Whole-chain transformation matrix:

`results/active_site_structure/local_geometry/O67940_vs_2WR8_superposition/O67940_to_2WR8_matrix.txt`

SHA-256:

`89af019e48ebfe23a0e0c15c2a96a0c1e3afb69a5f47046b20b72d6335ffd27e`

Permanent transformation/validation script:

`scripts/05_evolutionary_active_site_context/build_O67940_2WR8_global_superposition.py`

SHA-256:

`74a5c285c6ec75fa5523732a52bf886fbb62b9a8b40c7b8a7c05d88935cd37a8`

Derived O67940 coordinate representation in the 2WR8 frame:

`results/active_site_structure/local_geometry/O67940_vs_2WR8_superposition/O67940_on_2WR8.pdb`

SHA-256:

`d36064afde81f1e3d50796b3d0a1837a64fd3922c1de9d15104ddd2a4c925513`

Validation table:

`results/active_site_structure/local_geometry/O67940_vs_2WR8_superposition/O67940_vs_2WR8_superposition_validation.tsv`

SHA-256:

`dd2a67d2dd31d732b9046e016d27f4c39d1b3623a733b4d636419d134511d442`

TM-align treated O67940 as Chain_1 and 2WR8 as Chain_2. The comparison involved 251 versus 258 residues, with 248 aligned residues, RMSD 2.08 A and a TM-score of 0.87165 when normalized by the 258-residue 2WR8 reference. These values describe global structural similarity and the transformation context; they are not treated as biochemical-function evidence.

The TM-align matrix was applied directly to all 2007 O67940 coordinate records. The derived PDB preserves atom and residue identities and contains explicit REMARK 999 provenance records identifying it as a derived visualization coordinate representation rather than a new structural model.

Rigid-body validation showed:

- determinant of rotation matrix = 1.000000000039
- maximum absolute orthogonality error = 8.493e-11
- maximum coordinate serialization error = 0.000500 A
- maximum change in the previously frozen D69/R76/H126 C-alpha, C-beta, functional minimum-distance and centroid geometry after transformation = 0.000895 A

The 2WR8 reference file remained unchanged.

The global fit used no local D69/R76/H126 fitting. Consequently, subsequent visualization of those residues will use an independently determined whole-chain transformation rather than forcing the mechanistic positions into agreement.

The transformed PDB contains 11 separate provenance REMARK records, contains no literal escaped-newline tokens and keeps each provenance record within the conventional 80-column PDB width.

The derived PDB and validation table were regenerated deterministically and reproduced byte-for-byte before freezing.

This layer supports reproducible visualization and spatial comparison only. It does not demonstrate equivalent catalysis, biochemical function, substrate specificity or oligomeric state.

## 2026-12-16 — SalL and FDAS biological-assembly ligand context frozen

Biological assembly context was reconstructed directly from the frozen RCSB mmCIF assembly definitions using Gemmi 0.7.5. This step was performed before any O67940-to-halogenase ligand-pocket comparison because ligand environments can span protomer interfaces and therefore cannot be treated as purely intrachain geometry.

Inputs:

- `data/pdb/2Q6I.cif`
  SHA-256:
  `be9a8458785ce9b4f0b170243cc7bace10e7fb83ddeccf39ac6d82c7c95e5cf4`

- `data/pdb/1RQP.cif`
  SHA-256:
  `1900f8b311a75ed3321fc5282bb8fbff2683fc6471b159a413a4c84f1b98aa35`

Permanent script:

`scripts/05_evolutionary_active_site_context/audit_halogenase_assembly_context.py`

SHA-256:

`ec1dbe34949792713d77b38c26a0871c56e4ed7705f079b01d14cd70d6366b08`

Derived outputs:

- `results/active_site_structure/local_geometry/halogenase_pocket/O67940_halogenase_assembly_summary.tsv`
  SHA-256:
  `0730a3fdc7bb318fff267f01d493f5ec8c269e88ec175867f097ed04b2c0673b`

- `results/active_site_structure/local_geometry/halogenase_pocket/O67940_halogenase_assembly_landmark_copies.tsv`
  SHA-256:
  `ed2937daec4a1a6fb63921c7601bd5676db86f880010de73f2335430c796df63`

- `results/active_site_structure/local_geometry/halogenase_pocket/O67940_halogenase_ligand_chain_minima.tsv`
  SHA-256:
  `a95c1cfc2cc3565ad62b33b88673669509c6a56aa19bfd59d02888cd191c16ef`

- `results/active_site_structure/local_geometry/halogenase_pocket/O67940_halogenase_assembly_validation.tsv`
  SHA-256:
  `24e9a43c00af92a2ab88f84e65f6a7fe92fbf9a1d0fb43de5a5b1473ee13185b`

Assembly 1 of 2Q6I reconstructed as the expected trimer with polymer chains A1, A2 and A3. The assembly contained three copies each of the experimentally anchored SalL Y70 and G131 positions and three symmetry-equivalent copies each of 5CD500 and MET600.

For every 5CD500 copy, two polymer protomers were directly proximal to the ligand: minimum ligand-to-chain heavy-atom distances were 2.5436 A and 2.8670 A, whereas the third protomer was 14.2888 A away. The symmetry-equivalent ligand sites reproduced this topology. MET600 showed the same two-protomer organization, with nearest-chain minima of 3.0081 A and 3.0496 A and the third protomer 16.9433 A away.

Assembly 1 of 1RQP reconstructed as the expected hexamer with polymer chains A1, B1, C1, A2, B2 and C2. The assembly contained six copies each of the experimentally anchored FDAS T75 and S158 positions and six symmetry-equivalent SAM500 copies.

For every SAM500 copy, two protomers were directly proximal to the ligand. The two nearest chain minima ranged from 2.4965 A to 2.6721 A, whereas the third nearest protomer was at least 15.2928 A away for the corresponding symmetry-equivalent sites.

These chain-minimum measurements establish biological-assembly ligand context and demonstrate that both SalL and FDAS ligand environments are directly proximal to two polymer protomers.

They do not yet identify which Y70/G131 or T75/S158 copy is the ligand-facing mechanistic counterpart, do not define a complete active-site contact shell, and do not constitute evidence that O67940 binds the same ligands or has the same activity.

The four derived tables were regenerated deterministically and reproduced byte-for-byte before freezing.
