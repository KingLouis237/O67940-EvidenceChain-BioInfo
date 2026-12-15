#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
import csv
import hashlib
import json
import math

import gemmi


EXPECTED_GEMMI = "0.7.5"

REGISTRY = Path(
    "results/active_site_structure/local_geometry/"
    "O67940_local_geometry_input_registry.tsv"
)

CHECKSUMS = Path("metadata/checksums_sha256.txt")

OUTDIR = Path(
    "results/active_site_structure/local_geometry"
)

GEOMETRY_OUT = OUTDIR / (
    "O67940_hat_drh_ca_geometry.tsv"
)

CONFIDENCE_OUT = OUTDIR / (
    "O67940_hat_drh_confidence.tsv"
)

VALIDATION_OUT = OUTDIR / (
    "O67940_hat_drh_ca_geometry_validation.tsv"
)


PAIR_ORDER = [
    ("D", "R"),
    ("D", "H"),
    ("R", "H"),
]

ROLE_MAP = {
    "O67940": {
        "D": "D69_HAT",
        "R": "R76_HAT",
        "H": "H126_HAT",
    },
    "2WR8": {
        "D": "D68_HAT",
        "R": "R75_HAT",
        "H": "H127_HAT",
    },
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(
            lambda: handle.read(1024 * 1024),
            b"",
        ):
            h.update(chunk)

    return h.hexdigest()


def checksum_registry() -> dict[str, str]:
    output = {}

    for line in CHECKSUMS.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        digest, filename = line.split(
            maxsplit=1
        )

        if filename in output:
            raise SystemExit(
                "STOP: duplicate checksum entry: "
                + filename
            )

        output[filename] = digest

    return output


def verify_registered_file(path: Path) -> str:

    registered = checksum_registry()

    expected = registered.get(
        str(path)
    )

    if expected is None:
        raise SystemExit(
            f"STOP: file not checksum-registered: {path}"
        )

    observed = sha256(path)

    if observed != expected:
        raise SystemExit(
            f"STOP: checksum mismatch: {path}\n"
            f"registered={expected}\n"
            f"observed={observed}"
        )

    return observed


def load_registry():
    with REGISTRY.open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(
            csv.DictReader(
                handle,
                delimiter="\t",
            )
        )


def unique_landmark(
    rows,
    structure_id,
    role_id,
):
    matches = [
        row
        for row in rows
        if (
            row["record_type"] == "landmark"
            and row["structure_id"] == structure_id
            and row["role_id"] == role_id
        )
    ]

    if len(matches) != 1:
        raise SystemExit(
            "STOP: expected exactly one landmark "
            f"{structure_id}/{role_id}; "
            f"observed={len(matches)}"
        )

    return matches[0]


def o67940_ca_coordinate(
    structure,
    landmark,
):
    model = structure[0]

    try:
        chain = model[
            landmark["auth_chain"]
        ]
    except KeyError:
        raise SystemExit(
            "STOP: O67940 chain missing: "
            + landmark["auth_chain"]
        )

    residues = [
        residue
        for residue in chain
        if residue.seqid.num
        == int(landmark["auth_resnum"])
    ]

    if len(residues) != 1:
        raise SystemExit(
            "STOP: O67940 residue not unique: "
            f"{landmark['role_id']}"
        )

    residue = residues[0]

    if (
        residue.name
        != landmark["resname_or_component"]
    ):
        raise SystemExit(
            "STOP: O67940 residue identity mismatch "
            f"for {landmark['role_id']}"
        )

    atoms = [
        atom
        for atom in residue
        if atom.name.strip() == "CA"
    ]

    if len(atoms) != 1:
        raise SystemExit(
            "STOP: O67940 CA atom not unique for "
            f"{landmark['role_id']}"
        )

    atom = atoms[0]

    return (
        atom.pos.x,
        atom.pos.y,
        atom.pos.z,
        float(atom.b_iso),
    )


def normalize_cif(value: str) -> str:
    if (
        len(value) >= 2
        and value[0] == value[-1]
        and value[0] in {"'", '"'}
    ):
        return value[1:-1]

    return value


def cif_columns(path, tags):

    doc = gemmi.cif.read_file(
        str(path)
    )

    block = doc.sole_block()

    columns = {}

    for tag in tags:
        values = [
            normalize_cif(value)
            for value in block.find_values(tag)
        ]

        if not values:
            raise SystemExit(
                f"STOP: {path} lacks {tag}"
            )

        columns[tag] = values

    lengths = {
        len(values)
        for values in columns.values()
    }

    if len(lengths) != 1:
        raise SystemExit(
            f"STOP: inconsistent CIF columns in {path}"
        )

    return columns


def experimental_ca_coordinate(
    path,
    landmark,
):

    tags = [
        "_atom_site.group_PDB",
        "_atom_site.auth_atom_id",
        "_atom_site.auth_comp_id",
        "_atom_site.auth_asym_id",
        "_atom_site.auth_seq_id",
        "_atom_site.label_alt_id",
        "_atom_site.occupancy",
        "_atom_site.Cartn_x",
        "_atom_site.Cartn_y",
        "_atom_site.Cartn_z",
    ]

    cols = cif_columns(
        path,
        tags,
    )

    n = len(
        cols["_atom_site.group_PDB"]
    )

    matches = []

    for i in range(n):

        if (
            cols["_atom_site.group_PDB"][i]
            != "ATOM"
        ):
            continue

        if (
            cols["_atom_site.auth_asym_id"][i]
            != landmark["auth_chain"]
        ):
            continue

        if (
            cols["_atom_site.auth_seq_id"][i]
            != landmark["auth_resnum"]
        ):
            continue

        if (
            cols["_atom_site.auth_comp_id"][i]
            != landmark["resname_or_component"]
        ):
            continue

        if (
            cols["_atom_site.auth_atom_id"][i]
            != "CA"
        ):
            continue

        matches.append(i)

    if len(matches) != 1:
        raise SystemExit(
            "STOP: experimental CA atom not unique "
            f"for {landmark['role_id']}; "
            f"observed={len(matches)}"
        )

    i = matches[0]

    altloc = cols[
        "_atom_site.label_alt_id"
    ][i]

    occupancy = cols[
        "_atom_site.occupancy"
    ][i]

    if altloc not in {".", "?"}:
        raise SystemExit(
            "STOP: unexpected CA alternate "
            f"conformation for {landmark['role_id']}: "
            f"{altloc}"
        )

    if occupancy != "1.00":
        raise SystemExit(
            "STOP: unexpected CA occupancy for "
            f"{landmark['role_id']}: {occupancy}"
        )

    return (
        float(cols["_atom_site.Cartn_x"][i]),
        float(cols["_atom_site.Cartn_y"][i]),
        float(cols["_atom_site.Cartn_z"][i]),
    )


def distance(a, b):
    return math.sqrt(
        sum(
            (x - y) ** 2
            for x, y in zip(a, b)
        )
    )


def main():

    if gemmi.__version__ != EXPECTED_GEMMI:
        raise SystemExit(
            "STOP: expected Gemmi "
            f"{EXPECTED_GEMMI}; "
            f"observed={gemmi.__version__}"
        )

    for output in [
        GEOMETRY_OUT,
        CONFIDENCE_OUT,
        VALIDATION_OUT,
    ]:
        if output.exists():
            raise SystemExit(
                f"STOP: output already exists: {output}"
            )

    registry_sha = verify_registered_file(
        REGISTRY
    )

    rows = load_registry()

    if len(rows) != 29:
        raise SystemExit(
            "STOP: expected frozen 29-row registry; "
            f"observed={len(rows)}"
        )

    landmarks = {}

    for structure_id in (
        "O67940",
        "2WR8",
    ):
        landmarks[structure_id] = {}

        for short_role in ("D", "R", "H"):
            landmarks[
                structure_id
            ][short_role] = unique_landmark(
                rows,
                structure_id,
                ROLE_MAP[
                    structure_id
                ][short_role],
            )

    # Validate frozen source files.
    for structure_id in (
        "O67940",
        "2WR8",
    ):
        paths = {
            Path(row["source_file"])
            for row in landmarks[
                structure_id
            ].values()
        }

        if len(paths) != 1:
            raise SystemExit(
                "STOP: inconsistent coordinate source "
                f"for {structure_id}"
            )

        source_path = next(iter(paths))

        observed_sha = sha256(
            source_path
        )

        expected_shas = {
            row["source_sha256"]
            for row in landmarks[
                structure_id
            ].values()
        }

        if expected_shas != {
            observed_sha
        }:
            raise SystemExit(
                "STOP: source SHA mismatch for "
                f"{structure_id}"
            )

    # ----------------------------------------------------------
    # Coordinates
    # ----------------------------------------------------------

    af_path = Path(
        landmarks["O67940"]["D"][
            "source_file"
        ]
    )

    af_structure = gemmi.read_structure(
        str(af_path)
    )

    if len(af_structure) != 1:
        raise SystemExit(
            "STOP: expected one AlphaFold model."
        )

    chain_a = af_structure[0]["A"]

    observed_resnums = [
        residue.seqid.num
        for residue in chain_a
        if residue.het_flag == "A"
    ]

    if observed_resnums != list(
        range(1, 252)
    ):
        raise SystemExit(
            "STOP: AlphaFold numbering is not "
            "continuous 1..251."
        )

    coordinates = {
        "O67940": {},
        "2WR8": {},
    }

    plddt = {}

    for short_role in ("D", "R", "H"):

        xyz = o67940_ca_coordinate(
            af_structure,
            landmarks["O67940"][
                short_role
            ],
        )

        coordinates["O67940"][
            short_role
        ] = xyz[:3]

        plddt[short_role] = xyz[3]

    wr8_path = Path(
        landmarks["2WR8"]["D"][
            "source_file"
        ]
    )

    for short_role in ("D", "R", "H"):
        coordinates["2WR8"][
            short_role
        ] = experimental_ca_coordinate(
            wr8_path,
            landmarks["2WR8"][
                short_role
            ],
        )

    # ----------------------------------------------------------
    # C-alpha geometry
    # ----------------------------------------------------------

    geometry_rows = []

    for structure_id in (
        "O67940",
        "2WR8",
    ):
        for role_a, role_b in PAIR_ORDER:

            lm_a = landmarks[
                structure_id
            ][role_a]

            lm_b = landmarks[
                structure_id
            ][role_b]

            d = distance(
                coordinates[
                    structure_id
                ][role_a],
                coordinates[
                    structure_id
                ][role_b],
            )

            geometry_rows.append({
                "structure_id":
                    structure_id,
                "structure_state":
                    lm_a["structure_state"],
                "coordinate_context":
                    lm_a["coordinate_context"],
                "chain":
                    lm_a["auth_chain"],
                "pair_id":
                    f"{role_a}-{role_b}",
                "role_a":
                    lm_a["role_id"],
                "residue_a":
                    (
                        lm_a[
                            "resname_or_component"
                        ]
                        + lm_a["auth_resnum"]
                    ),
                "role_b":
                    lm_b["role_id"],
                "residue_b":
                    (
                        lm_b[
                            "resname_or_component"
                        ]
                        + lm_b["auth_resnum"]
                    ),
                "atom_a": "CA",
                "atom_b": "CA",
                "distance_angstrom":
                    f"{d:.4f}",
                "evidence_scope":
                    (
                        "predicted_backbone_geometry"
                        if structure_id
                        == "O67940"
                        else
                        "experimental_backbone_geometry"
                    ),
            })

    # ----------------------------------------------------------
    # AlphaFold confidence
    # ----------------------------------------------------------

    pae_rows = [
        row
        for row in rows
        if (
            row["record_type"]
            == "confidence_source"
            and row["role_id"]
            == "PAE_source"
        )
    ]

    if len(pae_rows) != 1:
        raise SystemExit(
            "STOP: expected exactly one PAE source."
        )

    pae_path = Path(
        pae_rows[0]["source_file"]
    )

    observed_pae_sha = sha256(
        pae_path
    )

    if (
        observed_pae_sha
        != pae_rows[0]["source_sha256"]
    ):
        raise SystemExit(
            "STOP: frozen PAE source checksum mismatch."
        )

    with pae_path.open(
        encoding="utf-8"
    ) as handle:
        pae_obj = json.load(handle)

    matrix = pae_obj[0][
        "predicted_aligned_error"
    ]

    if not (
        len(matrix) == 251
        and all(
            len(row) == 251
            for row in matrix
        )
    ):
        raise SystemExit(
            "STOP: PAE matrix is not 251 x 251."
        )

    confidence_rows = []

    for role in ("D", "R", "H"):

        lm = landmarks[
            "O67940"
        ][role]

        confidence_rows.append({
            "record_type":
                "pLDDT",
            "role_i":
                lm["role_id"],
            "residue_i":
                (
                    lm[
                        "resname_or_component"
                    ]
                    + lm["auth_resnum"]
                ),
            "role_j": "",
            "residue_j": "",
            "value":
                f"{plddt[role]:.2f}",
            "unit":
                "score_0_to_100",
            "direction":
                "not_applicable",
            "notes":
                "AlphaFold CA-atom B-factor field.",
        })

    for role_i, role_j in [
        ("D", "R"),
        ("R", "D"),
        ("D", "H"),
        ("H", "D"),
        ("R", "H"),
        ("H", "R"),
    ]:

        lm_i = landmarks[
            "O67940"
        ][role_i]

        lm_j = landmarks[
            "O67940"
        ][role_j]

        residue_i = int(
            lm_i["auth_resnum"]
        )

        residue_j = int(
            lm_j["auth_resnum"]
        )

        value = matrix[
            residue_i - 1
        ][
            residue_j - 1
        ]

        confidence_rows.append({
            "record_type":
                "PAE",
            "role_i":
                lm_i["role_id"],
            "residue_i":
                (
                    lm_i[
                        "resname_or_component"
                    ]
                    + lm_i["auth_resnum"]
                ),
            "role_j":
                lm_j["role_id"],
            "residue_j":
                (
                    lm_j[
                        "resname_or_component"
                    ]
                    + lm_j["auth_resnum"]
                ),
            "value":
                str(value),
            "unit":
                "angstrom",
            "direction":
                (
                    f"error_at_{role_j}_when_aligned_on_{role_i}"
                ),
            "notes":
                (
                    "AFDB JSON PAE: expected positional error "
                    "at residue_j when aligned on residue_i; "
                    "source values are rounded to the nearest integer."
                ),
        })

    # ----------------------------------------------------------
    # Write derived outputs
    # ----------------------------------------------------------

    with GEOMETRY_OUT.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        columns = [
            "structure_id",
            "structure_state",
            "coordinate_context",
            "chain",
            "pair_id",
            "role_a",
            "residue_a",
            "role_b",
            "residue_b",
            "atom_a",
            "atom_b",
            "distance_angstrom",
            "evidence_scope",
        ]

        writer = csv.DictWriter(
            handle,
            fieldnames=columns,
            delimiter="\t",
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(
            geometry_rows
        )

    with CONFIDENCE_OUT.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        columns = [
            "record_type",
            "role_i",
            "residue_i",
            "role_j",
            "residue_j",
            "value",
            "unit",
            "direction",
            "notes",
        ]

        writer = csv.DictWriter(
            handle,
            fieldnames=columns,
            delimiter="\t",
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(
            confidence_rows
        )

    validation_rows = [
        {
            "check_id":
                "gemmi_version",
            "status":
                "PASS",
            "detail":
                f"Gemmi {gemmi.__version__}",
        },
        {
            "check_id":
                "input_registry_checksum",
            "status":
                "PASS",
            "detail":
                (
                    f"{REGISTRY} "
                    f"sha256={registry_sha}"
                ),
        },
        {
            "check_id":
                "registry_row_count",
            "status":
                "PASS",
            "detail":
                "29 frozen input records",
        },
        {
            "check_id":
                "alphafold_numbering",
            "status":
                "PASS",
            "detail":
                "O67940 chain A continuous residues 1..251",
        },
        {
            "check_id":
                "hat_landmarks",
            "status":
                "PASS",
            "detail":
                (
                    "O67940 D69/R76/H126 and "
                    "2WR8 D68/R75/H127 resolved "
                    "uniquely from frozen registry"
                ),
        },
        {
            "check_id":
                "geometry_rows",
            "status":
                "PASS",
            "detail":
                "6 C-alpha pairwise-distance rows",
        },
        {
            "check_id":
                "plddt_rows",
            "status":
                "PASS",
            "detail":
                "3 O67940 landmark pLDDT rows",
        },
        {
            "check_id":
                "pae_rows",
            "status":
                "PASS",
            "detail":
                "6 directed O67940 PAE rows",
        },
        {
            "check_id":
                "scope_boundary",
            "status":
                "PASS",
            "detail":
                (
                    "No C-beta, side-chain-contact, ligand, "
                    "assembly-expansion or functional-classification "
                    "analysis performed"
                ),
        },
    ]

    with VALIDATION_OUT.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "check_id",
                "status",
                "detail",
            ],
            delimiter="\t",
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(
            validation_rows
        )

    print(f"WROTE: {GEOMETRY_OUT}")
    print(f"WROTE: {CONFIDENCE_OUT}")
    print(f"WROTE: {VALIDATION_OUT}")

    print(
        f"geometry_rows={len(geometry_rows)}"
    )
    print(
        f"confidence_rows={len(confidence_rows)}"
    )

    print(
        f"geometry_sha256={sha256(GEOMETRY_OUT)}"
    )
    print(
        f"confidence_sha256={sha256(CONFIDENCE_OUT)}"
    )
    print(
        f"validation_sha256={sha256(VALIDATION_OUT)}"
    )

    print(
        "PASS: first prospectively specified "
        "D/R/H C-alpha geometry layer calculated."
    )


if __name__ == "__main__":
    main()
