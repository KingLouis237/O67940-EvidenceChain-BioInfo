#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
import csv
import hashlib
import math

import gemmi


EXPECTED_GEMMI = "0.7.5"

REGISTRY = Path(
    "results/active_site_structure/local_geometry/"
    "O67940_local_geometry_input_registry.tsv"
)

CHECKSUMS = Path("metadata/checksums_sha256.txt")

GEOMETRY_OUT = Path(
    "results/active_site_structure/local_geometry/"
    "O67940_hat_drh_functional_geometry.tsv"
)

QUALITY_OUT = Path(
    "results/active_site_structure/local_geometry/"
    "O67940_hat_drh_functional_atom_quality.tsv"
)

VALIDATION_OUT = Path(
    "results/active_site_structure/local_geometry/"
    "O67940_hat_drh_functional_geometry_validation.tsv"
)

EXPECTED_REGISTRY_SHA = (
    "c03f345b0a5c21a2b78eccac553b0ebd"
    "6476ac7673f614e460f2410f993e879f"
)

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

FUNCTIONAL_ATOMS = {
    "D": ["OD1", "OD2"],
    "R": ["NE", "NH1", "NH2"],
    "H": ["ND1", "NE2"],
}

PAIR_ORDER = [
    ("D", "R"),
    ("D", "H"),
    ("R", "H"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(
            lambda: handle.read(1024 * 1024),
            b"",
        ):
            h.update(chunk)

    return h.hexdigest()


def registered_checksums() -> dict[str, str]:
    result = {}

    for line in CHECKSUMS.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        digest, filename = line.split(
            maxsplit=1
        )

        if filename in result:
            raise SystemExit(
                "STOP: duplicate checksum entry: "
                + filename
            )

        result[filename] = digest

    return result


def verify_registered(path: Path) -> str:
    registry = registered_checksums()

    expected = registry.get(str(path))

    if expected is None:
        raise SystemExit(
            f"STOP: file not checksum-registered: {path}"
        )

    observed = sha256(path)

    if observed != expected:
        raise SystemExit(
            f"STOP: checksum mismatch for {path}\n"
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
            and
            row["structure_id"] == structure_id
            and
            row["role_id"] == role_id
        )
    ]

    if len(matches) != 1:
        raise SystemExit(
            "STOP: expected exactly one frozen landmark "
            f"{structure_id}/{role_id}; "
            f"observed={len(matches)}"
        )

    return matches[0]


def normalize_cif(value: str) -> str:
    if (
        len(value) >= 2
        and value[0] == value[-1]
        and value[0] in {"'", '"'}
    ):
        return value[1:-1]

    return value


def distance(a, b):
    return math.sqrt(
        sum(
            (x - y) ** 2
            for x, y in zip(a, b)
        )
    )


def centroid(atom_records):
    n = len(atom_records)

    if n == 0:
        raise SystemExit(
            "STOP: cannot calculate centroid of empty atom set."
        )

    return tuple(
        sum(atom["xyz"][axis] for atom in atom_records) / n
        for axis in range(3)
    )


def normalize_pdb_altloc(value) -> str:
    altloc = str(value).strip()

    if altloc in {"", "\x00"}:
        return "."

    return altloc


def predicted_atoms(
    structure,
    landmark,
    atom_names,
):
    model = structure[0]

    try:
        chain = model[
            landmark["auth_chain"]
        ]
    except KeyError:
        raise SystemExit(
            "STOP: predicted chain missing: "
            + landmark["auth_chain"]
        )

    residues = [
        residue
        for residue in chain
        if (
            residue.seqid.num
            == int(landmark["auth_resnum"])
            and
            residue.name
            == landmark["resname_or_component"]
        )
    ]

    if len(residues) != 1:
        raise SystemExit(
            "STOP: predicted landmark residue not "
            f"uniquely resolved: {landmark['role_id']}"
        )

    residue = residues[0]

    output = {}

    for atom_name in atom_names:

        matches = [
            atom
            for atom in residue
            if atom.name.strip() == atom_name
        ]

        if len(matches) != 1:
            raise SystemExit(
                "STOP: predicted functional atom not "
                f"uniquely resolved: "
                f"{landmark['role_id']}/{atom_name}; "
                f"observed={len(matches)}"
            )

        atom = matches[0]

        altloc = normalize_pdb_altloc(
            atom.altloc
        )

        if altloc != ".":
            raise SystemExit(
                "STOP: unexpected AlphaFold alternate "
                f"conformation: {landmark['role_id']}/"
                f"{atom_name} altloc={altloc}"
            )

        if abs(float(atom.occ) - 1.0) > 1e-6:
            raise SystemExit(
                "STOP: unexpected AlphaFold occupancy: "
                f"{landmark['role_id']}/{atom_name} "
                f"occupancy={atom.occ}"
            )

        output[atom_name] = {
            "xyz": (
                atom.pos.x,
                atom.pos.y,
                atom.pos.z,
            ),
            "occupancy": float(atom.occ),
            "altloc": altloc,
            "quality_value": float(atom.b_iso),
            "quality_type":
                "AlphaFold_pLDDT_in_PDB_B_factor_field",
        }

    return output


def cif_atom_rows(path: Path):
    tags = [
        "_atom_site.group_PDB",
        "_atom_site.auth_atom_id",
        "_atom_site.auth_comp_id",
        "_atom_site.auth_asym_id",
        "_atom_site.auth_seq_id",
        "_atom_site.label_alt_id",
        "_atom_site.occupancy",
        "_atom_site.B_iso_or_equiv",
        "_atom_site.Cartn_x",
        "_atom_site.Cartn_y",
        "_atom_site.Cartn_z",
    ]

    doc = gemmi.cif.read_file(str(path))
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
            f"STOP: inconsistent atom_site columns in {path}"
        )

    n = len(
        columns["_atom_site.group_PDB"]
    )

    return [
        {
            tag: columns[tag][i]
            for tag in tags
        }
        for i in range(n)
    ]


def experimental_atoms(
    rows,
    landmark,
    atom_names,
):
    output = {}

    for atom_name in atom_names:

        matches = [
            row
            for row in rows
            if (
                row["_atom_site.group_PDB"] == "ATOM"
                and
                row["_atom_site.auth_asym_id"]
                == landmark["auth_chain"]
                and
                row["_atom_site.auth_seq_id"]
                == landmark["auth_resnum"]
                and
                row["_atom_site.auth_comp_id"]
                == landmark["resname_or_component"]
                and
                row["_atom_site.auth_atom_id"]
                == atom_name
            )
        ]

        if len(matches) != 1:
            raise SystemExit(
                "STOP: experimental functional atom not "
                f"uniquely resolved: "
                f"{landmark['role_id']}/{atom_name}; "
                f"observed={len(matches)}"
            )

        row = matches[0]

        altloc = row[
            "_atom_site.label_alt_id"
        ]

        occupancy = float(
            row["_atom_site.occupancy"]
        )

        if altloc not in {".", "?"}:
            raise SystemExit(
                "STOP: unexpected experimental alternate "
                f"conformation: {landmark['role_id']}/"
                f"{atom_name} altloc={altloc}"
            )

        if abs(occupancy - 1.0) > 1e-6:
            raise SystemExit(
                "STOP: unexpected experimental occupancy: "
                f"{landmark['role_id']}/{atom_name} "
                f"occupancy={occupancy}"
            )

        output[atom_name] = {
            "xyz": (
                float(row["_atom_site.Cartn_x"]),
                float(row["_atom_site.Cartn_y"]),
                float(row["_atom_site.Cartn_z"]),
            ),
            "occupancy": occupancy,
            "altloc": altloc,
            "quality_value": float(
                row["_atom_site.B_iso_or_equiv"]
            ),
            "quality_type":
                "experimental_B_iso_or_equiv",
        }

    return output


def experimental_resolution(path: Path) -> float:

    doc = gemmi.cif.read_file(str(path))
    block = doc.sole_block()

    values = [
        normalize_cif(value)
        for value in block.find_values(
            "_refine.ls_d_res_high"
        )
        if normalize_cif(value) not in {
            ".",
            "?",
            "",
        }
    ]

    if len(values) != 1:
        raise SystemExit(
            "STOP: expected one experimental resolution "
            f"value in {path}; observed={len(values)}"
        )

    return float(values[0])


def main():

    if gemmi.__version__ != EXPECTED_GEMMI:
        raise SystemExit(
            "STOP: expected Gemmi "
            f"{EXPECTED_GEMMI}; "
            f"observed={gemmi.__version__}"
        )

    for path in (
        GEOMETRY_OUT,
        QUALITY_OUT,
        VALIDATION_OUT,
    ):
        if path.exists():
            raise SystemExit(
                f"STOP: output already exists: {path}"
            )

    registry_sha = verify_registered(
        REGISTRY
    )

    if registry_sha != EXPECTED_REGISTRY_SHA:
        raise SystemExit(
            "STOP: frozen input-registry SHA mismatch."
        )

    rows = load_registry()

    if len(rows) != 29:
        raise SystemExit(
            "STOP: expected 29 frozen registry rows; "
            f"observed={len(rows)}"
        )

    landmarks = {}

    for structure_id in (
        "O67940",
        "2WR8",
    ):
        landmarks[structure_id] = {}

        for role in ("D", "R", "H"):

            landmark = unique_landmark(
                rows,
                structure_id,
                ROLE_MAP[
                    structure_id
                ][role],
            )

            frozen_atoms = set(
                landmark["atom_scope"].split(",")
            )

            required_atoms = set(
                FUNCTIONAL_ATOMS[role]
            )

            missing = (
                required_atoms
                - frozen_atoms
            )

            if missing:
                raise SystemExit(
                    "STOP: required functional atoms "
                    "absent from frozen inventory for "
                    f"{structure_id}/{landmark['role_id']}: "
                    f"{sorted(missing)}"
                )

            landmarks[
                structure_id
            ][role] = landmark

    af_path = Path(
        landmarks["O67940"]["D"][
            "source_file"
        ]
    )

    wr8_path = Path(
        landmarks["2WR8"]["D"][
            "source_file"
        ]
    )

    for structure_id, path in (
        ("O67940", af_path),
        ("2WR8", wr8_path),
    ):

        expected_shas = {
            landmark["source_sha256"]
            for landmark in landmarks[
                structure_id
            ].values()
        }

        observed_sha = sha256(path)

        if expected_shas != {
            observed_sha
        }:
            raise SystemExit(
                "STOP: coordinate source SHA mismatch "
                f"for {structure_id}"
            )

    af_structure = gemmi.read_structure(
        str(af_path)
    )

    if len(af_structure) != 1:
        raise SystemExit(
            "STOP: expected one AlphaFold model."
        )

    wr8_rows = cif_atom_rows(
        wr8_path
    )

    resolution = experimental_resolution(
        wr8_path
    )

    atom_records = {
        "O67940": {},
        "2WR8": {},
    }

    for role in ("D", "R", "H"):

        atom_records["O67940"][
            role
        ] = predicted_atoms(
            af_structure,
            landmarks["O67940"][
                role
            ],
            FUNCTIONAL_ATOMS[
                role
            ],
        )

        atom_records["2WR8"][
            role
        ] = experimental_atoms(
            wr8_rows,
            landmarks["2WR8"][
                role
            ],
            FUNCTIONAL_ATOMS[
                role
            ],
        )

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

            atoms_a = atom_records[
                structure_id
            ][role_a]

            atoms_b = atom_records[
                structure_id
            ][role_b]

            candidates = []

            for atom_a in FUNCTIONAL_ATOMS[
                role_a
            ]:
                for atom_b in FUNCTIONAL_ATOMS[
                    role_b
                ]:

                    value = distance(
                        atoms_a[
                            atom_a
                        ]["xyz"],
                        atoms_b[
                            atom_b
                        ]["xyz"],
                    )

                    candidates.append(
                        (
                            value,
                            atom_a,
                            atom_b,
                        )
                    )

            candidates.sort(
                key=lambda item: (
                    item[0],
                    item[1],
                    item[2],
                )
            )

            min_value, min_atom_a, min_atom_b = (
                candidates[0]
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
                        lm_a["resname_or_component"]
                        + lm_a["auth_resnum"]
                    ),
                "functional_atoms_a":
                    ",".join(
                        FUNCTIONAL_ATOMS[
                            role_a
                        ]
                    ),
                "role_b":
                    lm_b["role_id"],
                "residue_b":
                    (
                        lm_b["resname_or_component"]
                        + lm_b["auth_resnum"]
                    ),
                "functional_atoms_b":
                    ",".join(
                        FUNCTIONAL_ATOMS[
                            role_b
                        ]
                    ),
                "measurement_type":
                    "minimum_functional_heavy_atom_distance",
                "atom_or_group_a":
                    min_atom_a,
                "atom_or_group_b":
                    min_atom_b,
                "distance_angstrom":
                    f"{min_value:.4f}",
                "measurement_definition":
                    (
                        "minimum Euclidean distance across "
                        "all predefined cross-group heavy-atom pairs"
                    ),
                "evidence_scope":
                    (
                        "predicted_side_chain_geometry"
                        if structure_id == "O67940"
                        else
                        "experimental_side_chain_geometry"
                    ),
            })

            centroid_a = centroid(
                [
                    atoms_a[
                        atom_name
                    ]
                    for atom_name
                    in FUNCTIONAL_ATOMS[
                        role_a
                    ]
                ]
            )

            centroid_b = centroid(
                [
                    atoms_b[
                        atom_name
                    ]
                    for atom_name
                    in FUNCTIONAL_ATOMS[
                        role_b
                    ]
                ]
            )

            centroid_value = distance(
                centroid_a,
                centroid_b,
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
                        lm_a["resname_or_component"]
                        + lm_a["auth_resnum"]
                    ),
                "functional_atoms_a":
                    ",".join(
                        FUNCTIONAL_ATOMS[
                            role_a
                        ]
                    ),
                "role_b":
                    lm_b["role_id"],
                "residue_b":
                    (
                        lm_b["resname_or_component"]
                        + lm_b["auth_resnum"]
                    ),
                "functional_atoms_b":
                    ",".join(
                        FUNCTIONAL_ATOMS[
                            role_b
                        ]
                    ),
                "measurement_type":
                    "functional_group_centroid_distance",
                "atom_or_group_a":
                    (
                        "centroid("
                        + ",".join(
                            FUNCTIONAL_ATOMS[
                                role_a
                            ]
                        )
                        + ")"
                    ),
                "atom_or_group_b":
                    (
                        "centroid("
                        + ",".join(
                            FUNCTIONAL_ATOMS[
                                role_b
                            ]
                        )
                        + ")"
                    ),
                "distance_angstrom":
                    f"{centroid_value:.4f}",
                "measurement_definition":
                    (
                        "Euclidean distance between unweighted "
                        "Cartesian centroids of predefined "
                        "functional heavy-atom groups"
                    ),
                "evidence_scope":
                    (
                        "predicted_side_chain_geometry"
                        if structure_id == "O67940"
                        else
                        "experimental_side_chain_geometry"
                    ),
            })

    geometry_columns = [
        "structure_id",
        "structure_state",
        "coordinate_context",
        "chain",
        "pair_id",
        "role_a",
        "residue_a",
        "functional_atoms_a",
        "role_b",
        "residue_b",
        "functional_atoms_b",
        "measurement_type",
        "atom_or_group_a",
        "atom_or_group_b",
        "distance_angstrom",
        "measurement_definition",
        "evidence_scope",
    ]

    with GEOMETRY_OUT.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=geometry_columns,
            delimiter="\t",
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(
            geometry_rows
        )

    quality_rows = []

    for structure_id in (
        "O67940",
        "2WR8",
    ):
        for role in ("D", "R", "H"):

            landmark = landmarks[
                structure_id
            ][role]

            residue = (
                landmark[
                    "resname_or_component"
                ]
                + landmark["auth_resnum"]
            )

            for atom_name in FUNCTIONAL_ATOMS[
                role
            ]:

                atom = atom_records[
                    structure_id
                ][role][atom_name]

                quality_rows.append({
                    "structure_id":
                        structure_id,
                    "role_id":
                        landmark["role_id"],
                    "residue":
                        residue,
                    "atom_name":
                        atom_name,
                    "occupancy":
                        f"{atom['occupancy']:.2f}",
                    "altloc":
                        atom["altloc"],
                    "coordinate_quality_value":
                        f"{atom['quality_value']:.2f}",
                    "coordinate_quality_type":
                        atom["quality_type"],
                    "resolution_angstrom":
                        (
                            "not_applicable"
                            if structure_id == "O67940"
                            else f"{resolution:.3f}"
                        ),
                    "evidence_scope":
                        (
                            "predicted_coordinate_quality"
                            if structure_id == "O67940"
                            else
                            "experimental_coordinate_quality"
                        ),
                })

    quality_columns = [
        "structure_id",
        "role_id",
        "residue",
        "atom_name",
        "occupancy",
        "altloc",
        "coordinate_quality_value",
        "coordinate_quality_type",
        "resolution_angstrom",
        "evidence_scope",
    ]

    with QUALITY_OUT.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=quality_columns,
            delimiter="\t",
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(
            quality_rows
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
                f"{REGISTRY} sha256={registry_sha}",
        },
        {
            "check_id":
                "functional_atom_definition",
            "status":
                "PASS",
            "detail":
                (
                    "Asp=OD1,OD2; "
                    "Arg=NE,NH1,NH2; "
                    "His=ND1,NE2"
                ),
        },
        {
            "check_id":
                "functional_atom_inventory",
            "status":
                "PASS",
            "detail":
                (
                    "all required functional atoms present "
                    "in frozen landmark atom inventories"
                ),
        },
        {
            "check_id":
                "coordinate_quality",
            "status":
                "PASS",
            "detail":
                (
                    "all selected functional atoms uniquely "
                    "resolved with occupancy 1.00 and no "
                    "alternate conformations"
                ),
        },
        {
            "check_id":
                "experimental_resolution",
            "status":
                "PASS",
            "detail":
                (
                    "2WR8 high-resolution limit extracted "
                    f"from mmCIF: {resolution:.3f} A"
                ),
        },
        {
            "check_id":
                "geometry_rows",
            "status":
                "PASS",
            "detail":
                (
                    "12 geometry rows: three residue pairs "
                    "x two structures x two predefined "
                    "measurement types"
                ),
        },
        {
            "check_id":
                "quality_rows",
            "status":
                "PASS",
            "detail":
                "14 functional-atom quality rows",
        },
        {
            "check_id":
                "assembly_scope",
            "status":
                "PASS",
            "detail":
                (
                    "intrachain geometry only; biological-"
                    "assembly expansion not required because "
                    "rigid-body assembly transforms preserve "
                    "within-protomer distances"
                ),
        },
        {
            "check_id":
                "scope_boundary",
            "status":
                "PASS",
            "detail":
                (
                    "No hydrogen-bond, salt-bridge, catalytic-"
                    "contact, ligand-relative or functional-"
                    "classification claim performed"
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
    print(f"WROTE: {QUALITY_OUT}")
    print(f"WROTE: {VALIDATION_OUT}")
    print(
        f"geometry_rows={len(geometry_rows)}"
    )
    print(
        f"quality_rows={len(quality_rows)}"
    )
    print(
        f"geometry_sha256={sha256(GEOMETRY_OUT)}"
    )
    print(
        f"quality_sha256={sha256(QUALITY_OUT)}"
    )
    print(
        f"validation_sha256={sha256(VALIDATION_OUT)}"
    )
    print(
        "PASS: prospectively specified D/R/H "
        "functional-group geometry calculated."
    )


if __name__ == "__main__":
    main()
