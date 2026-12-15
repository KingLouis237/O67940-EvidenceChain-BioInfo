#!/usr/bin/env python3

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


EXPECTED_UPSTREAM_SHA256 = (
    "619f275436b038ce27d1b4dfece408e21ba5807a77105638786b5be13b42c37f"
)

UPSTREAM = Path(
    "results/active_site_structure/"
    "dali_structural_neighbors/"
    "biological_metadata/derived/"
    "entity_consolidation/"
    "O67940_rcsb_uniprot_consolidation.tsv"
)

RAW_DIR = Path(
    "results/active_site_structure/"
    "dali_structural_neighbors/"
    "biological_metadata/uniprot_audit/"
    "raw/uniprot_2026-11-26"
)

OUT_DIR = Path(
    "results/active_site_structure/"
    "dali_structural_neighbors/"
    "biological_metadata/uniprot_audit/"
    "derived/reference_evidence"
)

REGISTRY = (
    OUT_DIR
    / "O67940_uniprot_reference_registry.tsv"
)

EVIDENCE_LONG = (
    OUT_DIR
    / "O67940_uniprot_reference_evidence_long.tsv"
)

VALIDATION = (
    OUT_DIR
    / "O67940_uniprot_reference_audit_validation.tsv"
)


FOCAL_COMMENT_TYPES = {
    "FUNCTION",
    "CATALYTIC ACTIVITY",
    "BIOPHYSICOCHEMICAL PROPERTIES",
    "ACTIVITY REGULATION",
    "DISRUPTION PHENOTYPE",
    "CAUTION",
    "SUBUNIT",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(
            lambda: handle.read(1024 * 1024),
            b"",
        ):
            h.update(chunk)

    return h.hexdigest()


def read_tsv(path: Path) -> tuple[list[dict[str, str]], list[str]]:

    with path.open(
        encoding="utf-8",
        newline="",
    ) as handle:

        reader = csv.DictReader(
            handle,
            delimiter="\t",
        )

        fields = list(
            reader.fieldnames or []
        )

        rows = list(reader)

    return rows, fields


def write_tsv(
    path: Path,
    rows: list[dict[str, object]],
    fields: list[str],
) -> None:

    if path.exists():
        raise SystemExit(
            "STOP: refusing to overwrite existing output: "
            f"{path}"
        )

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=fields,
            delimiter="\t",
            lineterminator="\n",
            extrasaction="raise",
        )

        writer.writeheader()

        for row in rows:
            writer.writerow(row)


def validate_raw_checksums() -> int:

    manifest = (
        RAW_DIR
        / "acquisition_checksums_sha256.txt"
    )

    if not manifest.exists():
        raise SystemExit(
            "STOP: raw acquisition checksum manifest missing."
        )

    checked = 0

    for raw_line in manifest.read_text(
        encoding="utf-8"
    ).splitlines():

        line = raw_line.strip()

        if not line:
            continue

        expected, filename = (
            line.split(maxsplit=1)
        )

        path = RAW_DIR / filename

        if not path.exists():
            raise SystemExit(
                "STOP: checksum target missing: "
                f"{path}"
            )

        observed = sha256_file(path)

        if observed != expected:
            raise SystemExit(
                "STOP: frozen raw checksum mismatch:\n"
                f"file={path}\n"
                f"expected={expected}\n"
                f"observed={observed}"
            )

        checked += 1

    return checked


def reviewed_status(entry_type: str) -> str:

    lower = entry_type.lower()

    if "unreviewed" in lower:
        return "unreviewed"

    if "reviewed" in lower:
        return "reviewed"

    return "unknown"


def evidence_token(
    evidence: dict,
) -> str:

    code = evidence.get(
        "evidenceCode",
        "NO_CODE",
    )

    source = evidence.get(
        "source",
        "NO_SOURCE",
    )

    identifier = evidence.get(
        "id",
        "NO_ID",
    )

    return (
        f"{code}|{source}|{identifier}"
    )


def evidence_list(
    obj: dict | list | None,
) -> list[dict]:

    if not obj:
        return []

    if isinstance(obj, dict):
        values = obj.get(
            "evidences"
        ) or []

        return [
            item
            for item in values
            if isinstance(item, dict)
        ]

    return []


def walk_evidence(
    obj,
    path: str = "$",
) -> list[tuple[str, dict]]:

    hits: list[
        tuple[str, dict]
    ] = []

    if isinstance(obj, dict):

        if isinstance(
            obj.get("evidenceCode"),
            str,
        ):
            hits.append(
                (path, obj)
            )

        for key, value in obj.items():
            hits.extend(
                walk_evidence(
                    value,
                    f"{path}.{key}",
                )
            )

    elif isinstance(obj, list):

        for index, value in enumerate(obj):
            hits.extend(
                walk_evidence(
                    value,
                    f"{path}[{index}]",
                )
            )

    return hits


def flatten_scalars(
    obj,
    prefix: str = "",
) -> list[str]:

    values: list[str] = []

    if isinstance(obj, dict):

        for key, value in obj.items():

            if key == "evidences":
                continue

            new_prefix = (
                f"{prefix}.{key}"
                if prefix
                else key
            )

            if isinstance(
                value,
                (dict, list),
            ):
                values.extend(
                    flatten_scalars(
                        value,
                        new_prefix,
                    )
                )

            elif value is not None:

                text = str(value).replace(
                    "\t",
                    " ",
                ).replace(
                    "\n",
                    " ",
                )

                values.append(
                    f"{new_prefix}={text}"
                )

    elif isinstance(obj, list):

        for index, value in enumerate(obj):

            values.extend(
                flatten_scalars(
                    value,
                    f"{prefix}[{index}]",
                )
            )

    return values


def protein_name_and_evidence(
    record: dict,
) -> tuple[
    str,
    str,
    str,
]:

    desc = (
        record.get(
            "proteinDescription"
        )
        or {}
    )

    recommended = (
        desc.get(
            "recommendedName"
        )
        or {}
    )

    full = (
        recommended.get(
            "fullName"
        )
        or {}
    )

    if full.get("value"):

        evidence = ";".join(
            evidence_token(ev)
            for ev in evidence_list(full)
        ) or "none"

        return (
            str(full["value"]),
            "recommended",
            evidence,
        )

    submissions = (
        desc.get(
            "submissionNames"
        )
        or []
    )

    if submissions:

        first = submissions[0]

        full = (
            first.get(
                "fullName"
            )
            or {}
        )

        if full.get("value"):

            evidence = ";".join(
                evidence_token(ev)
                for ev in evidence_list(
                    full
                )
            ) or "none"

            return (
                str(full["value"]),
                "submitted",
                evidence,
            )

    return (
        "not_present",
        "none",
        "none",
    )


def xref_counts(
    record: dict,
) -> Counter:

    xrefs = (
        record.get(
            "uniProtKBCrossReferences"
        )
        or []
    )

    return Counter(
        xref.get(
            "database",
            "UNKNOWN",
        )
        for xref in xrefs
    )


def experimental_function_pmids(
    record: dict,
) -> list[str]:

    pmids: set[str] = set()

    for comment in (
        record.get(
            "comments"
        )
        or []
    ):

        if comment.get(
            "commentType"
        ) not in {
            "FUNCTION",
            "CATALYTIC ACTIVITY",
        }:
            continue

        for _, evidence in (
            walk_evidence(comment)
        ):

            if (
                evidence.get(
                    "evidenceCode"
                )
                == "ECO:0000269"
                and evidence.get(
                    "source"
                )
                == "PubMed"
                and evidence.get(
                    "id"
                )
            ):
                pmids.add(
                    str(
                        evidence["id"]
                    )
                )

    return sorted(pmids)


def load_json(
    accession: str,
) -> dict:

    path = (
        RAW_DIR
        / f"{accession}.json"
    )

    if not path.exists():
        raise SystemExit(
            "STOP: missing UniProt JSON: "
            f"{path}"
        )

    with path.open(
        encoding="utf-8"
    ) as handle:

        record = json.load(handle)

    observed = record.get(
        "primaryAccession"
    )

    if observed != accession:
        raise SystemExit(
            "STOP: UniProt accession mismatch:\n"
            f"requested={accession}\n"
            f"returned={observed}"
        )

    return record


def main() -> None:

    #
    # Frozen upstream validation
    #

    if not UPSTREAM.exists():
        raise SystemExit(
            "STOP: upstream consolidation table missing."
        )

    upstream_sha = sha256_file(
        UPSTREAM
    )

    if (
        upstream_sha
        != EXPECTED_UPSTREAM_SHA256
    ):
        raise SystemExit(
            "STOP: upstream SHA-256 mismatch:\n"
            f"expected={EXPECTED_UPSTREAM_SHA256}\n"
            f"observed={upstream_sha}"
        )

    raw_checksum_targets = (
        validate_raw_checksums()
    )

    upstream_rows, upstream_fields = (
        read_tsv(UPSTREAM)
    )

    expected_fields = [
        "uniprot_accession",
        "pdb_entry_count",
        "pdb_ids",
        "sequence_state_count",
        "sequence_state_ids",
        "sequence_lengths",
        "rcsb_mutation_counts",
        "source_organisms",
        "best_full_rank",
        "best_full_z",
        "pdb25_entries",
    ]

    if upstream_fields != expected_fields:
        raise SystemExit(
            "STOP: upstream schema differs "
            "from frozen expected schema."
        )

    if len(upstream_rows) != 9:
        raise SystemExit(
            "STOP: expected 9 upstream UniProt rows; "
            f"observed {len(upstream_rows)}."
        )

    upstream_accessions = [
        row["uniprot_accession"]
        for row in upstream_rows
    ]

    if len(set(upstream_accessions)) != 9:
        raise SystemExit(
            "STOP: upstream accessions are not unique."
        )


    accession_path = (
        RAW_DIR / "accessions.txt"
    )

    raw_accessions = [
        line.strip()
        for line in accession_path.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]

    if len(raw_accessions) != 9:
        raise SystemExit(
            "STOP: expected 9 raw UniProt accessions; "
            f"observed {len(raw_accessions)}."
        )

    if (
        set(raw_accessions)
        != set(upstream_accessions)
    ):
        raise SystemExit(
            "STOP: accession sets differ between "
            "RCSB consolidation and UniProt acquisition."
        )


    #
    # Derived registry + long evidence table
    #

    registry_rows: list[
        dict[str, object]
    ] = []

    evidence_rows: list[
        dict[str, object]
    ] = []

    reviewed_counter = Counter()

    accessions_with_exp_function = (
        set()
    )


    for upstream in upstream_rows:

        accession = upstream[
            "uniprot_accession"
        ]

        record = load_json(
            accession
        )

        entry_type = str(
            record.get(
                "entryType",
                "not_present",
            )
        )

        review = reviewed_status(
            entry_type
        )

        reviewed_counter[
            review
        ] += 1

        name, name_kind, name_evidence = (
            protein_name_and_evidence(
                record
            )
        )

        comments = (
            record.get(
                "comments"
            )
            or []
        )

        function_comments = [
            c
            for c in comments
            if c.get(
                "commentType"
            ) == "FUNCTION"
        ]

        catalytic_comments = [
            c
            for c in comments
            if c.get(
                "commentType"
            ) == "CATALYTIC ACTIVITY"
        ]

        experimental_pmids = (
            experimental_function_pmids(
                record
            )
        )

        if experimental_pmids:
            accessions_with_exp_function.add(
                accession
            )

        xrefs = xref_counts(
            record
        )

        audit = (
            record.get(
                "entryAudit"
            )
            or {}
        )

        sequence = (
            record.get(
                "sequence"
            )
            or {}
        )

        registry_rows.append({
            "uniprot_accession":
                accession,

            "entry_name":
                record.get(
                    "uniProtkbId",
                    "not_present",
                ),

            "entry_type":
                entry_type,

            "reviewed_status":
                review,

            "protein_name":
                name,

            "protein_name_kind":
                name_kind,

            "protein_name_evidence":
                name_evidence,

            "protein_existence":
                record.get(
                    "proteinExistence",
                    "not_present",
                ),

            "sequence_length":
                sequence.get(
                    "length",
                    "not_present",
                ),

            "entry_version":
                audit.get(
                    "entryVersion",
                    "not_present",
                ),

            "sequence_version":
                audit.get(
                    "sequenceVersion",
                    "not_present",
                ),

            "reference_count":
                len(
                    record.get(
                        "references"
                    )
                    or []
                ),

            "comment_count":
                len(comments),

            "pdb_xref_count":
                xrefs["PDB"],

            "interpro_xref_count":
                xrefs["InterPro"],

            "pfam_xref_count":
                xrefs["Pfam"],

            "go_xref_count":
                xrefs["GO"],

            "function_comment_count":
                len(
                    function_comments
                ),

            "catalytic_activity_count":
                len(
                    catalytic_comments
                ),

            "experimental_function_or_catalytic_evidence_present":
                "yes"
                if experimental_pmids
                else "no",

            "experimental_function_or_catalytic_pmids":
                ",".join(
                    experimental_pmids
                )
                if experimental_pmids
                else "none",

            "dali_pdb_entry_count":
                upstream[
                    "pdb_entry_count"
                ],

            "dali_pdb_ids":
                upstream[
                    "pdb_ids"
                ],

            "dali_sequence_state_count":
                upstream[
                    "sequence_state_count"
                ],

            "dali_sequence_state_ids":
                upstream[
                    "sequence_state_ids"
                ],

            "dali_sequence_lengths":
                upstream[
                    "sequence_lengths"
                ],

            "dali_rcsb_mutation_counts":
                upstream[
                    "rcsb_mutation_counts"
                ],

            "dali_source_organisms":
                upstream[
                    "source_organisms"
                ],

            "best_full_dali_rank":
                upstream[
                    "best_full_rank"
                ],

            "best_full_dali_z":
                upstream[
                    "best_full_z"
                ],

            "pdb25_entries":
                upstream[
                    "pdb25_entries"
                ],
        })


        #
        # Evidence-long representation.
        #
        # One row per evidence-bearing focal
        # comment assertion. If a focal comment
        # has no explicit evidence object, retain
        # one row with evidence_code="none".
        #

        for comment_index, comment in enumerate(
            comments
        ):

            comment_type = comment.get(
                "commentType",
                "UNKNOWN",
            )

            if (
                comment_type
                not in FOCAL_COMMENT_TYPES
            ):
                continue

            scalar_summary = " | ".join(
                flatten_scalars(
                    comment
                )
            )

            reaction = (
                comment.get(
                    "reaction"
                )
                or {}
            )

            reaction_name = (
                reaction.get(
                    "name"
                )
                or "none"
            )

            ec_number = (
                reaction.get(
                    "ecNumber"
                )
                or "none"
            )

            evidence_hits = (
                walk_evidence(
                    comment,
                    path=(
                        f"comments["
                        f"{comment_index}]"
                    ),
                )
            )

            if not evidence_hits:

                evidence_rows.append({
                    "uniprot_accession":
                        accession,

                    "comment_index":
                        comment_index,

                    "assertion_type":
                        comment_type,

                    "assertion_summary":
                        scalar_summary
                        or "none",

                    "reaction_name":
                        reaction_name,

                    "ec_number":
                        ec_number,

                    "evidence_path":
                        "none",

                    "evidence_code":
                        "none",

                    "evidence_source":
                        "none",

                    "evidence_id":
                        "none",

                    "experimental_manual_assertion":
                        "no",
                })

                continue


            for (
                evidence_path,
                evidence,
            ) in evidence_hits:

                evidence_code = (
                    evidence.get(
                        "evidenceCode",
                        "none",
                    )
                )

                evidence_rows.append({
                    "uniprot_accession":
                        accession,

                    "comment_index":
                        comment_index,

                    "assertion_type":
                        comment_type,

                    "assertion_summary":
                        scalar_summary
                        or "none",

                    "reaction_name":
                        reaction_name,

                    "ec_number":
                        ec_number,

                    "evidence_path":
                        evidence_path,

                    "evidence_code":
                        evidence_code,

                    "evidence_source":
                        evidence.get(
                            "source",
                            "none",
                        ),

                    "evidence_id":
                        evidence.get(
                            "id",
                            "none",
                        ),

                    "experimental_manual_assertion":
                        (
                            "yes"
                            if evidence_code
                            == "ECO:0000269"
                            else "no"
                        ),
                })


    if len(registry_rows) != 9:
        raise SystemExit(
            "STOP: derived registry must contain 9 rows."
        )

    registry_ids = [
        str(
            row[
                "uniprot_accession"
            ]
        )
        for row in registry_rows
    ]

    if len(set(registry_ids)) != 9:
        raise SystemExit(
            "STOP: derived registry "
            "accessions are not unique."
        )


    registry_fields = [
        "uniprot_accession",
        "entry_name",
        "entry_type",
        "reviewed_status",
        "protein_name",
        "protein_name_kind",
        "protein_name_evidence",
        "protein_existence",
        "sequence_length",
        "entry_version",
        "sequence_version",
        "reference_count",
        "comment_count",
        "pdb_xref_count",
        "interpro_xref_count",
        "pfam_xref_count",
        "go_xref_count",
        "function_comment_count",
        "catalytic_activity_count",
        "experimental_function_or_catalytic_evidence_present",
        "experimental_function_or_catalytic_pmids",
        "dali_pdb_entry_count",
        "dali_pdb_ids",
        "dali_sequence_state_count",
        "dali_sequence_state_ids",
        "dali_sequence_lengths",
        "dali_rcsb_mutation_counts",
        "dali_source_organisms",
        "best_full_dali_rank",
        "best_full_dali_z",
        "pdb25_entries",
    ]


    evidence_fields = [
        "uniprot_accession",
        "comment_index",
        "assertion_type",
        "assertion_summary",
        "reaction_name",
        "ec_number",
        "evidence_path",
        "evidence_code",
        "evidence_source",
        "evidence_id",
        "experimental_manual_assertion",
    ]


    #
    # Validation table
    #

    validation_rows = [
        {
            "check":
                "upstream_sha256",
            "observed":
                upstream_sha,
            "expected":
                EXPECTED_UPSTREAM_SHA256,
            "status":
                "PASS",
        },
        {
            "check":
                "raw_checksum_targets_verified",
            "observed":
                raw_checksum_targets,
            "expected":
                20,
            "status":
                (
                    "PASS"
                    if raw_checksum_targets == 20
                    else "FAIL"
                ),
        },
        {
            "check":
                "upstream_rows",
            "observed":
                len(upstream_rows),
            "expected":
                9,
            "status":
                "PASS",
        },
        {
            "check":
                "raw_accession_count",
            "observed":
                len(raw_accessions),
            "expected":
                9,
            "status":
                "PASS",
        },
        {
            "check":
                "accession_sets_identical",
            "observed":
                "yes",
            "expected":
                "yes",
            "status":
                "PASS",
        },
        {
            "check":
                "registry_rows",
            "observed":
                len(registry_rows),
            "expected":
                9,
            "status":
                "PASS",
        },
        {
            "check":
                "registry_unique_accessions",
            "observed":
                len(
                    set(registry_ids)
                ),
            "expected":
                9,
            "status":
                "PASS",
        },

        #
        # Biological observations below are
        # deliberately not prespecified PASS
        # criteria.
        #

        {
            "check":
                "reviewed_accessions",
            "observed":
                reviewed_counter[
                    "reviewed"
                ],
            "expected":
                "not_prespecified",
            "status":
                "OBSERVED",
        },
        {
            "check":
                "unreviewed_accessions",
            "observed":
                reviewed_counter[
                    "unreviewed"
                ],
            "expected":
                "not_prespecified",
            "status":
                "OBSERVED",
        },
        {
            "check":
                "accessions_with_experimental_function_or_catalytic_evidence",
            "observed":
                len(
                    accessions_with_exp_function
                ),
            "expected":
                "not_prespecified",
            "status":
                "OBSERVED",
        },
        {
            "check":
                "evidence_long_rows",
            "observed":
                len(evidence_rows),
            "expected":
                "not_prespecified",
            "status":
                "OBSERVED",
        },
    ]


    OUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    write_tsv(
        REGISTRY,
        registry_rows,
        registry_fields,
    )

    write_tsv(
        EVIDENCE_LONG,
        evidence_rows,
        evidence_fields,
    )

    write_tsv(
        VALIDATION,
        validation_rows,
        [
            "check",
            "observed",
            "expected",
            "status",
        ],
    )


    print(
        "PASS: UniProt reference evidence "
        "extraction completed."
    )

    print(
        f"registry_rows={len(registry_rows)}"
    )

    print(
        f"evidence_long_rows={len(evidence_rows)}"
    )

    print(
        "reviewed_accessions="
        f"{reviewed_counter['reviewed']}"
    )

    print(
        "unreviewed_accessions="
        f"{reviewed_counter['unreviewed']}"
    )

    print(
        "accessions_with_experimental_"
        "function_or_catalytic_evidence="
        f"{len(accessions_with_exp_function)}"
    )

    print(
        f"registry={REGISTRY}"
    )

    print(
        f"evidence_long={EVIDENCE_LONG}"
    )

    print(
        f"validation={VALIDATION}"
    )


if __name__ == "__main__":
    main()
