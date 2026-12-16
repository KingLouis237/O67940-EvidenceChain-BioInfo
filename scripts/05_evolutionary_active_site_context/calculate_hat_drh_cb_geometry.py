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

OUTPUT = Path(
    "results/active_site_structure/local_geometry/"
    "O67940_hat_drh_cb_geometry.tsv"
)

VALIDATION = Path(
    "results/active_site_structure/local_geometry/"
    "O67940_hat_drh_cb_geometry_validation.tsv"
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
            and row["structure_id"] == structure_id
            and row["role_id"] == role_id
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


def experimental_cb(
    path: Path,
    landmark: dict[str, str],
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

    doc = gemmi.cif.read_file(str(path))
    block = doc.sole_block()

    columns = {}

    for tag in tags:
        values = [
            normalize_cif(v)
            for v in block.find_values(tag)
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

    matches = []

    for i in range(
        len(columns["_atom_site.group_PDB"])
    ):
        if (
            columns["_atom_site.group_PDB"][i] == "ATOM"
            and
            columns["_atom_site.auth_asym_id"][i]
            == landmark["auth_chain"]
            and
            columns["_atom_site.auth_seq_id"][i]
            == landmark["auth_resnum"]
            and
            columns["_atom_site.auth_comp_id"][i]
            == landmark["resname_or_component"]
            and
            columns["_atom_site.auth_atom_id"][i]
            == "CB"
        ):
            matches.append(i)

    if len(matches) != 1:
        raise SystemExit(
            "STOP: experimental CB not uniquely resolved "
            f"for {landmark['role_id']}; "
            f"observed={len(matches)}"
        )

    i = matches[0]

    altloc = columns[
        "_atom_site.label_alt_id"
    ][i]

    occupancy = columns[
        "_atom_site.occupancy"
    ][i]

    if altloc not in {".", "?"}:
        raise SystemExit(
            "STOP: unexpected alternate conformation "
            f"for {landmark['role_id']}: {altloc}"
        )

    if occupancy != "1.00":
        raise SystemExit(
            "STOP: unexpected occupancy "
            f"for {landmark['role_id']}: {occupancy}"
        )

    return (
        float(columns["_atom_site.Cartn_x"][i]),
        float(columns["_atom_site.Cartn_y"][i]),
        float(columns["_atom_site.Cartn_z"][i]),
    )


def predicted_cb(
    structure,
    landmark,
):
    model = structure[0]

    chain = model[
        landmark["auth_chain"]
    ]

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

    atoms = [
        atom
        for atom in residues[0]
        if atom.name.strip() == "CB"
    ]

    if len(atoms) != 1:
        raise SystemExit(
            "STOP: predicted CB not uniquely resolved "
            f"for {landmark['role_id']}; "
            f"observed={len(atoms)}"
        )

    atom = atoms[0]

    return (
        atom.pos.x,
        atom.pos.y,
        atom.pos.z,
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

    for path in (OUTPUT, VALIDATION):
        if path.exists():
            raise SystemExit(
                f"STOP: output already exists: {path}"
            )

    registry_sha = verify_registered(REGISTRY)

    if registry_sha != EXPECTED_REGISTRY_SHA:
        raise SystemExit(
            "STOP: input registry is not the frozen "
            "pre-geometry version."
        )

    rows = load_registry()

    if len(rows) != 29:
        raise SystemExit(
            "STOP: expected 29 frozen input rows; "
            f"observed={len(rows)}"
        )

    landmarks = {}

    for structure_id in ("O67940", "2WR8"):
        landmarks[structure_id] = {}

        for short_role in ("D", "R", "H"):
            landmarks[structure_id][
                short_role
            ] = unique_landmark(
                rows,
                structure_id,
                ROLE_MAP[
                    structure_id
                ][short_role],
            )

    # Confirm all three residues explicitly include CB
    # in the frozen atom inventory.
    for structure_id in ("O67940", "2WR8"):
        for short_role in ("D", "R", "H"):

            landmark = landmarks[
                structure_id
            ][short_role]

            atoms = landmark[
                "atom_scope"
            ].split(",")

            if "CB" not in atoms:
                raise SystemExit(
                    "STOP: CB absent from frozen atom "
                    f"inventory for {structure_id}/"
                    f"{landmark['role_id']}"
                )

    coordinates = {
        "O67940": {},
        "2WR8": {},
    }

    af_path = Path(
        landmarks["O67940"]["D"][
            "source_file"
        ]
    )

    af_expected = {
        row["source_sha256"]
        for row in landmarks[
            "O67940"
        ].values()
    }

    if af_expected != {sha256(af_path)}:
        raise SystemExit(
            "STOP: AlphaFold coordinate SHA mismatch."
        )

    af_structure = gemmi.read_structure(
        str(af_path)
    )

    for short_role in ("D", "R", "H"):
        coordinates["O67940"][
            short_role
        ] = predicted_cb(
            af_structure,
            landmarks["O67940"][
                short_role
            ],
        )

    wr8_path = Path(
        landmarks["2WR8"]["D"][
            "source_file"
        ]
    )

    wr8_expected = {
        row["source_sha256"]
        for row in landmarks[
            "2WR8"
        ].values()
    }

    if wr8_expected != {sha256(wr8_path)}:
        raise SystemExit(
            "STOP: 2WR8 coordinate SHA mismatch."
        )

    for short_role in ("D", "R", "H"):
        coordinates["2WR8"][
            short_role
        ] = experimental_cb(
            wr8_path,
            landmarks["2WR8"][
                short_role
            ],
        )

    output_rows = []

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

            value = distance(
                coordinates[
                    structure_id
                ][role_a],
                coordinates[
                    structure_id
                ][role_b],
            )

            output_rows.append({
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
                "role_b":
                    lm_b["role_id"],
                "residue_b":
                    (
                        lm_b["resname_or_component"]
                        + lm_b["auth_resnum"]
                    ),
                "atom_a":
                    "CB",
                "atom_b":
                    "CB",
                "distance_angstrom":
                    f"{value:.4f}",
                "measurement_scope":
                    "side_chain_root_spacing",
                "evidence_scope":
                    (
                        "predicted_side_chain_root_geometry"
                        if structure_id == "O67940"
                        else
                        "experimental_side_chain_root_geometry"
                    ),
            })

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
        "measurement_scope",
        "evidence_scope",
    ]

    with OUTPUT.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=columns,
            delimiter="\t",
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(output_rows)

    validation_rows = [
        {
            "check_id": "gemmi_version",
            "status": "PASS",
            "detail":
                f"Gemmi {gemmi.__version__}",
        },
        {
            "check_id": "input_registry_checksum",
            "status": "PASS",
            "detail":
                f"{REGISTRY} sha256={registry_sha}",
        },
        {
            "check_id": "landmark_resolution",
            "status": "PASS",
            "detail":
                (
                    "O67940 D69/R76/H126 and "
                    "2WR8 D68/R75/H127 resolved "
                    "uniquely from frozen registry"
                ),
        },
        {
            "check_id": "cb_inventory",
            "status": "PASS",
            "detail":
                (
                    "CB present in frozen atom inventory "
                    "for all six landmark residues"
                ),
        },
        {
            "check_id": "experimental_coordinate_quality",
            "status": "PASS",
            "detail":
                (
                    "2WR8 CB atoms uniquely resolved; "
                    "occupancy=1.00; no alternate "
                    "conformations"
                ),
        },
        {
            "check_id": "geometry_rows",
            "status": "PASS",
            "detail":
                "6 C-beta pairwise-distance rows",
        },
        {
            "check_id": "measurement_scope",
            "status": "PASS",
            "detail":
                (
                    "C-beta distances interpreted only "
                    "as side-chain-root spacing"
                ),
        },
        {
            "check_id": "scope_boundary",
            "status": "PASS",
            "detail":
                (
                    "No terminal functional-group, "
                    "hydrogen-bond, ligand-relative, "
                    "assembly-expansion or functional-"
                    "classification analysis performed"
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

    print(f"WROTE: {OUTPUT}")
    print(f"WROTE: {VALIDATION}")
    print(f"geometry_rows={len(output_rows)}")
    print(
        f"geometry_sha256={sha256(OUTPUT)}"
    )
    print(
        f"validation_sha256={sha256(VALIDATION)}"
    )
    print(
        "PASS: prospectively specified D/R/H "
        "C-beta side-chain-root geometry calculated."
    )


if __name__ == "__main__":
    main()
