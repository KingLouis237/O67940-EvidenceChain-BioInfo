#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
import csv
import hashlib
import math
import re


ORIGINAL = Path(
    "data/alphafold/AF-O67940-F1-model_v6.pdb"
)

REFERENCE = Path(
    "data/pdb/2WR8.pdb"
)

OUTDIR = Path(
    "results/active_site_structure/local_geometry/"
    "O67940_vs_2WR8_superposition"
)

LOG = OUTDIR / "O67940_vs_2WR8_tmalign.log"
MATRIX = OUTDIR / "O67940_to_2WR8_matrix.txt"

TRANSFORMED = OUTDIR / "O67940_on_2WR8.pdb"

VALIDATION = (
    OUTDIR
    / "O67940_vs_2WR8_superposition_validation.tsv"
)

EXPECTED = {
    ORIGINAL:
        "0bda0c9e85d92c562f1f82445d8c9e528b6cdc72499d5cbf9812960fddc6fa64",
    REFERENCE:
        "0d7c09fac5e228373001a1142c35f5f327bdcf454d9c1777c67edc36ceca67b8",
    LOG:
        "172ec6bacc21b09bb12e808e08737d307370a6b5d57459a4df323bf3d715ca3a",
    MATRIX:
        "89af019e48ebfe23a0e0c15c2a96a0c1e3afb69a5f47046b20b72d6335ffd27e",
}


LANDMARKS = {
    "D69": {
        "resname": "ASP",
        "resseq": 69,
        "atoms": [
            "CA",
            "CB",
            "OD1",
            "OD2",
        ],
    },
    "R76": {
        "resname": "ARG",
        "resseq": 76,
        "atoms": [
            "CA",
            "CB",
            "NE",
            "NH1",
            "NH2",
        ],
    },
    "H126": {
        "resname": "HIS",
        "resseq": 126,
        "atoms": [
            "CA",
            "CB",
            "ND1",
            "NE2",
        ],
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


def verify_inputs():

    for path, expected in EXPECTED.items():

        if not path.is_file():
            raise SystemExit(
                f"STOP: missing required file: {path}"
            )

        observed = sha256(path)

        if observed != expected:
            raise SystemExit(
                f"STOP: checksum mismatch for {path}\n"
                f"expected={expected}\n"
                f"observed={observed}"
            )


def parse_matrix():

    rows = []

    for line in MATRIX.read_text(
        encoding="utf-8"
    ).splitlines():

        match = re.match(
            r"^\s*([012])\s+"
            r"([-+0-9.eE]+)\s+"
            r"([-+0-9.eE]+)\s+"
            r"([-+0-9.eE]+)\s+"
            r"([-+0-9.eE]+)\s*$",
            line,
        )

        if match:
            rows.append(
                (
                    int(match.group(1)),
                    float(match.group(2)),
                    float(match.group(3)),
                    float(match.group(4)),
                    float(match.group(5)),
                )
            )

    if len(rows) != 3:
        raise SystemExit(
            "STOP: expected exactly three TM-align "
            f"matrix rows; observed={len(rows)}"
        )

    rows.sort(
        key=lambda item: item[0]
    )

    if [
        row[0]
        for row in rows
    ] != [0, 1, 2]:
        raise SystemExit(
            "STOP: matrix row indices are not 0,1,2."
        )

    t = [
        row[1]
        for row in rows
    ]

    u = [
        [
            row[2],
            row[3],
            row[4],
        ]
        for row in rows
    ]

    return t, u


def determinant_3x3(m):

    return (
        m[0][0]
        * (
            m[1][1] * m[2][2]
            - m[1][2] * m[2][1]
        )
        - m[0][1]
        * (
            m[1][0] * m[2][2]
            - m[1][2] * m[2][0]
        )
        + m[0][2]
        * (
            m[1][0] * m[2][1]
            - m[1][1] * m[2][0]
        )
    )


def orthogonality_error(u):

    max_error = 0.0

    for i in range(3):
        for j in range(3):

            value = sum(
                u[k][i] * u[k][j]
                for k in range(3)
            )

            target = (
                1.0
                if i == j
                else 0.0
            )

            max_error = max(
                max_error,
                abs(value - target),
            )

    return max_error


def transform_xyz(xyz, t, u):

    x, y, z = xyz

    return (
        t[0]
        + u[0][0] * x
        + u[0][1] * y
        + u[0][2] * z,

        t[1]
        + u[1][0] * x
        + u[1][1] * y
        + u[1][2] * z,

        t[2]
        + u[2][0] * x
        + u[2][1] * y
        + u[2][2] * z,
    )


def parse_pdb_coordinate(line: str):

    if not line.startswith(
        ("ATOM  ", "HETATM")
    ):
        return None

    if len(line) < 54:
        raise SystemExit(
            "STOP: malformed short coordinate line."
        )

    try:
        xyz = (
            float(line[30:38]),
            float(line[38:46]),
            float(line[46:54]),
        )
    except ValueError as exc:
        raise SystemExit(
            "STOP: could not parse PDB coordinate."
        ) from exc

    return xyz


def atom_identity(line: str):

    return (
        line[0:6],
        line[6:11],
        line[12:16],
        line[16:17],
        line[17:20],
        line[21:22],
        line[22:26],
        line[26:27],
    )


def rewrite_xyz(
    line: str,
    xyz,
):

    x, y, z = xyz

    if not line.endswith("\n"):
        line = line + "\n"

    core = line[:-1]

    if len(core) < 54:
        core = core.ljust(54)

    coord_text = (
        f"{x:8.3f}"
        f"{y:8.3f}"
        f"{z:8.3f}"
    )

    return (
        core[:30]
        + coord_text
        + core[54:]
        + "\n"
    )


def distance(a, b):

    return math.sqrt(
        sum(
            (x - y) ** 2
            for x, y in zip(a, b)
        )
    )


def centroid(points):

    return tuple(
        sum(
            point[i]
            for point in points
        )
        / len(points)
        for i in range(3)
    )


def load_selected_atoms(path: Path):

    selected = {}

    for line in path.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.startswith(
            "ATOM  "
        ):
            continue

        chain = line[21:22]
        resname = line[17:20].strip()
        resseq = int(line[22:26])
        atom_name = line[12:16].strip()

        if chain != "A":
            continue

        for role, spec in LANDMARKS.items():

            if (
                resname == spec["resname"]
                and
                resseq == spec["resseq"]
                and
                atom_name in spec["atoms"]
            ):

                key = (
                    role,
                    atom_name,
                )

                if key in selected:
                    raise SystemExit(
                        "STOP: selected atom duplicated: "
                        f"{key}"
                    )

                selected[key] = (
                    float(line[30:38]),
                    float(line[38:46]),
                    float(line[46:54]),
                )

    expected_keys = {
        (
            role,
            atom_name,
        )
        for role, spec in LANDMARKS.items()
        for atom_name in spec["atoms"]
    }

    if set(selected) != expected_keys:

        missing = sorted(
            expected_keys
            - set(selected)
        )

        extra = sorted(
            set(selected)
            - expected_keys
        )

        raise SystemExit(
            "STOP: landmark atom inventory mismatch\n"
            f"missing={missing}\n"
            f"extra={extra}"
        )

    return selected


def geometry_signature(atoms):

    output = {}

    # C-alpha triangle
    for a, b in (
        ("D69", "R76"),
        ("D69", "H126"),
        ("R76", "H126"),
    ):
        output[
            f"CA_{a}_{b}"
        ] = distance(
            atoms[(a, "CA")],
            atoms[(b, "CA")],
        )

    # C-beta triangle
    for a, b in (
        ("D69", "R76"),
        ("D69", "H126"),
        ("R76", "H126"),
    ):
        output[
            f"CB_{a}_{b}"
        ] = distance(
            atoms[(a, "CB")],
            atoms[(b, "CB")],
        )

    groups = {
        "D69": [
            atoms[("D69", "OD1")],
            atoms[("D69", "OD2")],
        ],
        "R76": [
            atoms[("R76", "NE")],
            atoms[("R76", "NH1")],
            atoms[("R76", "NH2")],
        ],
        "H126": [
            atoms[("H126", "ND1")],
            atoms[("H126", "NE2")],
        ],
    }

    for a, b in (
        ("D69", "R76"),
        ("D69", "H126"),
        ("R76", "H126"),
    ):

        minimum = min(
            distance(x, y)
            for x in groups[a]
            for y in groups[b]
        )

        output[
            f"MIN_{a}_{b}"
        ] = minimum

        output[
            f"CENTROID_{a}_{b}"
        ] = distance(
            centroid(groups[a]),
            centroid(groups[b]),
        )

    return output


def main():

    verify_inputs()

    if TRANSFORMED.exists():
        raise SystemExit(
            f"STOP: output already exists: {TRANSFORMED}"
        )

    if VALIDATION.exists():
        raise SystemExit(
            f"STOP: output already exists: {VALIDATION}"
        )

    log_text = LOG.read_text(
        encoding="utf-8"
    )

    expected_log_fragments = [
        "TM-align (Version 20220412)",
        (
            "Name of Chain_1: "
            "data/alphafold/"
            "AF-O67940-F1-model_v6.pdb "
            "(to be superimposed onto Chain_2)"
        ),
        (
            "Name of Chain_2: "
            "data/pdb/2WR8.pdb"
        ),
        "Length of Chain_1: 251 residues",
        "Length of Chain_2: 258 residues",
        "Aligned length= 248",
        "RMSD=   2.08",
        (
            "TM-score= 0.87165 "
            "(if normalized by length of Chain_2"
        ),
    ]

    for fragment in expected_log_fragments:
        if fragment not in log_text:
            raise SystemExit(
                "STOP: expected TM-align log fragment "
                f"not found: {fragment}"
            )

    t, u = parse_matrix()

    det = determinant_3x3(u)
    ortho_error = orthogonality_error(u)

    if abs(det - 1.0) > 1e-8:
        raise SystemExit(
            "STOP: rotation determinant not sufficiently "
            f"close to +1: {det}"
        )

    if ortho_error > 1e-8:
        raise SystemExit(
            "STOP: rotation matrix is not sufficiently "
            f"orthogonal: max_error={ortho_error}"
        )

    original_lines = ORIGINAL.read_text(
        encoding="utf-8"
    ).splitlines(
        keepends=True
    )

    output_lines = []

    coordinate_count = 0
    exact_transformed = []

    for line in original_lines:

        xyz = parse_pdb_coordinate(line)

        if xyz is None:
            output_lines.append(line)
            continue

        transformed_xyz = transform_xyz(
            xyz,
            t,
            u,
        )

        exact_transformed.append(
            (
                atom_identity(line),
                transformed_xyz,
            )
        )

        output_lines.append(
            rewrite_xyz(
                line,
                transformed_xyz,
            )
        )

        coordinate_count += 1

    if coordinate_count != 2007:
        raise SystemExit(
            "STOP: expected 2007 transformed coordinate "
            f"records; observed={coordinate_count}"
        )

    provenance_remarks = [
        "REMARK 999 DERIVED COORDINATE REPRESENTATION FOR VISUALIZATION\n",
        "REMARK 999 SOURCE: CANONICAL O67940 ALPHAFOLD MODEL V6\n",
        "REMARK 999 GLOBAL WHOLE-CHAIN TM-ALIGN SUPERPOSITION ONTO 2WR8\n",
        "REMARK 999 TM-ALIGN VERSION 20220412; NO LOCAL D/R/H FITTING\n",
        "REMARK 999 MATRIX SHA256:\n",
        "REMARK 999 " + sha256(MATRIX) + "\n",
        "REMARK 999 SOURCE O67940 SHA256:\n",
        "REMARK 999 " + sha256(ORIGINAL) + "\n",
        "REMARK 999 REFERENCE 2WR8 SHA256:\n",
        "REMARK 999 " + sha256(REFERENCE) + "\n",
        "REMARK 999 NOT A NEW STRUCTURAL MODEL OR BIOCHEMICAL ASSIGNMENT\n",
    ]

    insert_index = 1 if output_lines else 0

    output_lines[
        insert_index:insert_index
    ] = provenance_remarks

    TRANSFORMED.write_text(
        "".join(output_lines),
        encoding="utf-8",
    )

    transformed_lines = TRANSFORMED.read_text(
        encoding="utf-8"
    ).splitlines()

    provenance_lines = [
        line
        for line in transformed_lines
        if line.startswith("REMARK 999 ")
    ]

    if len(provenance_lines) != 11:
        raise SystemExit(
            "STOP: expected 11 separate REMARK 999 "
            f"records; observed={len(provenance_lines)}"
        )

    if any(
        r"\n" in line
        for line in provenance_lines
    ):
        raise SystemExit(
            "STOP: literal escaped newline remains "
            "inside provenance REMARK records."
        )

    overlong_provenance = [
        (line_number, len(line), line)
        for line_number, line in enumerate(
            provenance_lines,
            start=1,
        )
        if len(line) > 80
    ]

    if overlong_provenance:
        raise SystemExit(
            "STOP: provenance REMARK records exceed "
            "80 PDB columns: "
            f"{overlong_provenance}"
        )

    serialized = [
        (
            atom_identity(line),
            parse_pdb_coordinate(line),
        )
        for line in transformed_lines
        if line.startswith(
            ("ATOM  ", "HETATM")
        )
    ]

    if len(serialized) != coordinate_count:
        raise SystemExit(
            "STOP: transformed coordinate count changed "
            "after serialization."
        )

    identities_exact = all(
        exact_identity == serialized_identity
        for (
            exact_identity,
            _
        ), (
            serialized_identity,
            _
        )
        in zip(
            exact_transformed,
            serialized,
        )
    )

    if not identities_exact:
        raise SystemExit(
            "STOP: atom/residue identities changed "
            "during coordinate transformation."
        )

    max_axis_serialization_error = max(
        abs(exact_xyz[axis] - written_xyz[axis])
        for (
            _,
            exact_xyz
        ), (
            _,
            written_xyz
        )
        in zip(
            exact_transformed,
            serialized,
        )
        for axis in range(3)
    )

    if max_axis_serialization_error > 0.00051:
        raise SystemExit(
            "STOP: PDB serialization coordinate error "
            "exceeds expected 0.001-A precision."
        )

    original_atoms = load_selected_atoms(
        ORIGINAL
    )

    transformed_atoms = load_selected_atoms(
        TRANSFORMED
    )

    original_geometry = geometry_signature(
        original_atoms
    )

    transformed_geometry = geometry_signature(
        transformed_atoms
    )

    geometry_deltas = {
        key:
            transformed_geometry[key]
            - original_geometry[key]
        for key in original_geometry
    }

    max_geometry_delta = max(
        abs(value)
        for value in geometry_deltas.values()
    )

    # PDB coordinates are written to 0.001 A,
    # so allow a small serialization-derived tolerance.
    if max_geometry_delta > 0.002:
        raise SystemExit(
            "STOP: internal O67940 geometry changed "
            f"unexpectedly: max_delta={max_geometry_delta}"
        )

    validation_rows = [
        {
            "check_id":
                "input_checksums",
            "status":
                "PASS",
            "detail":
                (
                    "canonical O67940, 2WR8, raw TM-align "
                    "log and matrix matched expected SHA-256"
                ),
        },
        {
            "check_id":
                "tmalign_version",
            "status":
                "PASS",
            "detail":
                "TM-align Version 20220412",
        },
        {
            "check_id":
                "alignment_direction",
            "status":
                "PASS",
            "detail":
                (
                    "O67940 Chain_1 globally superimposed "
                    "onto 2WR8 Chain_2"
                ),
        },
        {
            "check_id":
                "alignment_summary",
            "status":
                "PASS",
            "detail":
                (
                    "251 vs 258 residues; aligned length "
                    "248; RMSD 2.08 A; reference-normalized "
                    "TM-score 0.87165"
                ),
        },
        {
            "check_id":
                "rotation_determinant",
            "status":
                "PASS",
            "detail":
                f"det(U)={det:.12f}",
        },
        {
            "check_id":
                "rotation_orthogonality",
            "status":
                "PASS",
            "detail":
                (
                    "max_abs(U^T U - I)="
                    f"{ortho_error:.3e}"
                ),
        },
        {
            "check_id":
                "transformed_coordinate_count",
            "status":
                "PASS",
            "detail":
                (
                    f"{coordinate_count} coordinate "
                    "records transformed"
                ),
        },
        {
            "check_id":
                "atom_identity_preservation",
            "status":
                "PASS",
            "detail":
                (
                    "record, serial, atom, altloc, residue, "
                    "chain, residue number and insertion code "
                    "preserved"
                ),
        },
        {
            "check_id":
                "pdb_serialization_precision",
            "status":
                "PASS",
            "detail":
                (
                    "maximum axis error after 0.001-A PDB "
                    "serialization="
                    f"{max_axis_serialization_error:.6f} A"
                ),
        },
        {
            "check_id":
                "internal_geometry_invariance",
            "status":
                "PASS",
            "detail":
                (
                    "C-alpha, C-beta, functional minimum "
                    "and centroid distances for D69/R76/H126 "
                    "preserved after rigid transformation; "
                    f"max_abs_delta={max_geometry_delta:.6f} A"
                ),
        },
        {
            "check_id":
                "reference_unchanged",
            "status":
                "PASS",
            "detail":
                (
                    "2WR8 remained an unchanged reference "
                    f"with SHA-256={sha256(REFERENCE)}"
                ),
        },
        {
            "check_id":
                "fit_scope",
            "status":
                "PASS",
            "detail":
                (
                    "single whole-chain TM-align transform; "
                    "no local D69/R76/H126 fitting"
                ),
        },
        {
            "check_id":
                "transformed_pdb_provenance",
            "status":
                "PASS",
            "detail":
                (
                    "11 separate REMARK 999 provenance "
                    "records present; no literal escaped "
                    "newline tokens; all <=80 columns"
                ),
        },
        {
            "check_id":
                "interpretation_scope",
            "status":
                "PASS",
            "detail":
                (
                    "superposition supports visualization "
                    "and spatial comparison only; no "
                    "biochemical-function inference"
                ),
        },
    ]

    with VALIDATION.open(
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

    print(f"WROTE: {TRANSFORMED}")
    print(f"WROTE: {VALIDATION}")

    print(
        "transformed_coordinate_count="
        f"{coordinate_count}"
    )

    print(
        "rotation_determinant="
        f"{det:.12f}"
    )

    print(
        "orthogonality_max_error="
        f"{ortho_error:.3e}"
    )

    print(
        "max_serialization_axis_error="
        f"{max_axis_serialization_error:.6f}"
    )

    print(
        "max_internal_geometry_delta="
        f"{max_geometry_delta:.6f}"
    )

    print(
        "transformed_sha256="
        f"{sha256(TRANSFORMED)}"
    )

    print(
        "validation_sha256="
        f"{sha256(VALIDATION)}"
    )

    print(
        "PASS: globally fitted O67940 coordinate "
        "representation generated and validated."
    )


if __name__ == "__main__":
    main()
