#!/usr/bin/env python3

from pathlib import Path
from collections import defaultdict
import csv
import hashlib
import math
import gemmi


OUTDIR = Path(
    "results/active_site_structure/local_geometry/"
    "halogenase_pocket"
)

SUMMARY = (
    OUTDIR
    / "O67940_halogenase_assembly_summary.tsv"
)

LANDMARKS = (
    OUTDIR
    / "O67940_halogenase_assembly_landmark_copies.tsv"
)

MINIMA = (
    OUTDIR
    / "O67940_halogenase_ligand_chain_minima.tsv"
)

VALIDATION = (
    OUTDIR
    / "O67940_halogenase_assembly_validation.tsv"
)


CASES = {
    "2Q6I_SalL": {
        "path": Path("data/pdb/2Q6I.cif"),
        "sha256":
            "be9a8458785ce9b4f0b170243cc7bace"
            "10e7fb83ddeccf39ac6d82c7c95e5cf4",
        "assembly": "1",
        "expected_oligomeric_details": "trimeric",
        "expected_polymer_chains": 3,
        "expected_landmark_copies": 6,
        "expected_ligand_copies": 6,
        "landmarks": {
            ("TYR", 70): "SALL_Y70",
            ("GLY", 131): "SALL_G131",
        },
        "ligands": {
            ("5CD", 500): "5CD500",
            ("MET", 600): "MET600",
        },
    },

    "1RQP_FDAS": {
        "path": Path("data/pdb/1RQP.cif"),
        "sha256":
            "1900f8b311a75ed3321fc5282bb8fbff"
            "2683fc6471b159a413a4c84f1b98aa35",
        "assembly": "1",
        "expected_oligomeric_details": "hexameric",
        "expected_polymer_chains": 6,
        "expected_landmark_copies": 12,
        "expected_ligand_copies": 6,
        "landmarks": {
            ("THR", 75): "FDAS_T75",
            ("SER", 158): "FDAS_S158",
        },
        "ligands": {
            ("SAM", 500): "SAM500",
        },
    },
}


def sha256(path):
    h = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(
            lambda: handle.read(1024 * 1024),
            b"",
        ):
            h.update(chunk)

    return h.hexdigest()


def distance(a, b):
    dx = a.pos.x - b.pos.x
    dy = a.pos.y - b.pos.y
    dz = a.pos.z - b.pos.z

    return math.sqrt(
        dx * dx
        + dy * dy
        + dz * dz
    )


def is_polymer(residue):
    return (
        residue.entity_type
        == gemmi.EntityType.Polymer
    )


def is_nonpolymer(residue):
    return (
        residue.entity_type
        == gemmi.EntityType.NonPolymer
    )


def write_tsv(path, fieldnames, rows):
    if path.exists():
        raise SystemExit(
            f"STOP: refusing to overwrite {path}"
        )

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=fieldnames,
            delimiter="\t",
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(rows)


for path in [
    SUMMARY,
    LANDMARKS,
    MINIMA,
    VALIDATION,
]:
    if path.exists():
        raise SystemExit(
            f"STOP: output already exists: {path}"
        )


summary_rows = []
landmark_rows = []
minimum_rows = []
validation_rows = []


for case_name, spec in CASES.items():

    observed_sha = sha256(
        spec["path"]
    )

    if observed_sha != spec["sha256"]:
        raise SystemExit(
            f"STOP: checksum mismatch for "
            f"{spec['path']}\n"
            f"expected={spec['sha256']}\n"
            f"observed={observed_sha}"
        )

    st = gemmi.read_structure(
        str(spec["path"])
    )

    assemblies = {
        a.name: a
        for a in st.assemblies
    }

    if spec["assembly"] not in assemblies:
        raise SystemExit(
            f"STOP: assembly {spec['assembly']} "
            f"missing from {spec['path']}"
        )

    assembly = assemblies[
        spec["assembly"]
    ]

    oligomeric_details = getattr(
        assembly,
        "oligomeric_details",
        "",
    )

    if (
        oligomeric_details
        != spec["expected_oligomeric_details"]
    ):
        raise SystemExit(
            f"STOP: unexpected oligomeric_details "
            f"for {case_name}: "
            f"{oligomeric_details}"
        )

    assembled = gemmi.make_assembly(
        assembly,
        st[0],
        gemmi.HowToNameCopiedChain.AddNumber,
    )

    polymer_chains = []

    for chain in assembled:

        if any(
            is_polymer(residue)
            for residue in chain
        ):
            polymer_chains.append(
                chain
            )

    if (
        len(polymer_chains)
        != spec["expected_polymer_chains"]
    ):
        raise SystemExit(
            f"STOP: unexpected polymer-chain count "
            f"for {case_name}: "
            f"{len(polymer_chains)}"
        )

    landmark_count = 0

    for chain in polymer_chains:

        for residue in chain:

            if not is_polymer(residue):
                continue

            key = (
                residue.name,
                residue.seqid.num,
            )

            if key not in spec["landmarks"]:
                continue

            landmark_count += 1

            landmark_rows.append({
                "structure":
                    case_name,
                "assembly_id":
                    spec["assembly"],
                "polymer_chain":
                    chain.name,
                "polymer_subchain":
                    (
                        residue.subchain
                        if residue.subchain
                        else "."
                    ),
                "landmark_id":
                    spec["landmarks"][key],
                "residue_name":
                    residue.name,
                "auth_seq_id":
                    residue.seqid.num,
                "atom_names":
                    ",".join(
                        atom.name
                        for atom in residue
                    ),
            })

    if (
        landmark_count
        != spec["expected_landmark_copies"]
    ):
        raise SystemExit(
            f"STOP: unexpected landmark-copy count "
            f"for {case_name}: "
            f"{landmark_count}"
        )

    ligand_records = []

    for chain in assembled:

        for residue in chain:

            if not is_nonpolymer(residue):
                continue

            key = (
                residue.name,
                residue.seqid.num,
            )

            if key not in spec["ligands"]:
                continue

            ligand_records.append(
                (
                    chain,
                    residue,
                    spec["ligands"][key],
                )
            )

    if (
        len(ligand_records)
        != spec["expected_ligand_copies"]
    ):
        raise SystemExit(
            f"STOP: unexpected ligand-copy count "
            f"for {case_name}: "
            f"{len(ligand_records)}"
        )

    for (
        ligand_chain,
        ligand,
        ligand_id,
    ) in ligand_records:

        ligand_atoms = [
            atom
            for atom in ligand
            if not atom.is_hydrogen()
        ]

        chain_minima = []

        for polymer_chain in polymer_chains:

            best = None

            for residue in polymer_chain:

                if not is_polymer(residue):
                    continue

                for atom in residue:

                    if atom.is_hydrogen():
                        continue

                    for lig_atom in ligand_atoms:

                        d = distance(
                            atom,
                            lig_atom,
                        )

                        if (
                            best is None
                            or d < best[0]
                        ):
                            best = (
                                d,
                                residue,
                                atom,
                                lig_atom,
                            )

            if best is None:
                raise SystemExit(
                    "STOP: no polymer distance found"
                )

            chain_minima.append(
                (
                    best[0],
                    polymer_chain,
                    best[1],
                    best[2],
                    best[3],
                )
            )

        chain_minima.sort(
            key=lambda row: (
                row[0],
                row[1].name,
            )
        )

        for rank, (
            d,
            polymer_chain,
            residue,
            polymer_atom,
            ligand_atom,
        ) in enumerate(
            chain_minima,
            start=1,
        ):

            minimum_rows.append({
                "structure":
                    case_name,
                "assembly_id":
                    spec["assembly"],
                "ligand_id":
                    ligand_id,
                "ligand_chain":
                    ligand_chain.name,
                "ligand_subchain":
                    (
                        ligand.subchain
                        if ligand.subchain
                        else "."
                    ),
                "ligand_name":
                    ligand.name,
                "ligand_auth_seq_id":
                    ligand.seqid.num,
                "polymer_chain":
                    polymer_chain.name,
                "rank":
                    rank,
                "minimum_heavy_atom_distance_A":
                    f"{d:.4f}",
                "closest_polymer_residue":
                    residue.name,
                "closest_polymer_auth_seq_id":
                    residue.seqid.num,
                "closest_polymer_atom":
                    polymer_atom.name,
                "closest_ligand_atom":
                    ligand_atom.name,
            })

    summary_rows.append({
        "structure":
            case_name,
        "source_cif":
            str(spec["path"]),
        "source_sha256":
            observed_sha,
        "assembly_id":
            spec["assembly"],
        "author_determined":
            str(
                getattr(
                    assembly,
                    "author_determined",
                    None,
                )
            ),
        "software_determined":
            str(
                getattr(
                    assembly,
                    "software_determined",
                    None,
                )
            ),
        "oligomeric_details":
            oligomeric_details,
        "polymer_chain_count":
            len(polymer_chains),
        "polymer_chain_names":
            ",".join(
                chain.name
                for chain in polymer_chains
            ),
        "landmark_copy_count":
            landmark_count,
        "ligand_copy_count":
            len(ligand_records),
    })

    validation_rows.extend([
        {
            "structure":
                case_name,
            "check_id":
                "input_checksum",
            "status":
                "PASS",
            "detail":
                observed_sha,
        },
        {
            "structure":
                case_name,
            "check_id":
                "assembly_identity",
            "status":
                "PASS",
            "detail":
                (
                    f"assembly={spec['assembly']}; "
                    f"oligomeric_details="
                    f"{oligomeric_details}"
                ),
        },
        {
            "structure":
                case_name,
            "check_id":
                "polymer_chain_count",
            "status":
                "PASS",
            "detail":
                str(
                    len(polymer_chains)
                ),
        },
        {
            "structure":
                case_name,
            "check_id":
                "landmark_copy_count",
            "status":
                "PASS",
            "detail":
                str(
                    landmark_count
                ),
        },
        {
            "structure":
                case_name,
            "check_id":
                "ligand_copy_count",
            "status":
                "PASS",
            "detail":
                str(
                    len(ligand_records)
                ),
        },
    ])


write_tsv(
    SUMMARY,
    [
        "structure",
        "source_cif",
        "source_sha256",
        "assembly_id",
        "author_determined",
        "software_determined",
        "oligomeric_details",
        "polymer_chain_count",
        "polymer_chain_names",
        "landmark_copy_count",
        "ligand_copy_count",
    ],
    summary_rows,
)

write_tsv(
    LANDMARKS,
    [
        "structure",
        "assembly_id",
        "polymer_chain",
        "polymer_subchain",
        "landmark_id",
        "residue_name",
        "auth_seq_id",
        "atom_names",
    ],
    landmark_rows,
)

write_tsv(
    MINIMA,
    [
        "structure",
        "assembly_id",
        "ligand_id",
        "ligand_chain",
        "ligand_subchain",
        "ligand_name",
        "ligand_auth_seq_id",
        "polymer_chain",
        "rank",
        "minimum_heavy_atom_distance_A",
        "closest_polymer_residue",
        "closest_polymer_auth_seq_id",
        "closest_polymer_atom",
        "closest_ligand_atom",
    ],
    minimum_rows,
)

write_tsv(
    VALIDATION,
    [
        "structure",
        "check_id",
        "status",
        "detail",
    ],
    validation_rows,
)


print(f"gemmi_version={gemmi.__version__}")
print(f"WROTE: {SUMMARY}")
print(f"WROTE: {LANDMARKS}")
print(f"WROTE: {MINIMA}")
print(f"WROTE: {VALIDATION}")

print(
    f"summary_rows={len(summary_rows)}"
)
print(
    f"landmark_rows={len(landmark_rows)}"
)
print(
    f"minimum_rows={len(minimum_rows)}"
)
print(
    f"validation_rows={len(validation_rows)}"
)

for path in [
    SUMMARY,
    LANDMARKS,
    MINIMA,
    VALIDATION,
]:
    print(
        f"{path.name}_sha256="
        f"{sha256(path)}"
    )

print(
    "PASS: halogenase biological-assembly "
    "context audited."
)
