#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
from collections import defaultdict
import csv
import hashlib
import json

import gemmi


EXPECTED_GEMMI = "0.7.5"

ROOT = Path(".")

OUTDIR = Path(
    "results/active_site_structure/local_geometry"
)

REGISTRY = OUTDIR / (
    "O67940_local_geometry_input_registry.tsv"
)

VALIDATION = OUTDIR / (
    "O67940_local_geometry_input_registry_validation.tsv"
)

CHECKSUM_REGISTRY = Path(
    "metadata/checksums_sha256.txt"
)


SOURCES = {
    "O67940_AF": Path(
        "data/alphafold/AF-O67940-F1-model_v6.pdb"
    ),
    "O67940_PAE": Path(
        "data/alphafold/"
        "AF-O67940-F1-predicted_aligned_error_v6.json"
    ),
    "2WR8": Path("data/pdb/2WR8.cif"),
    "2Q6I": Path("data/pdb/2Q6I.cif"),
    "1RQP": Path("data/pdb/1RQP.cif"),
}


ASSEMBLY_CONTEXT = {
    "O67940": {
        "coordinate_context": "predicted_monomer",
        "target_assembly_id": "not_applicable",
        "assembly_oper_expression": "not_applicable",
        "assembly_asym_id_list": "A",
        "assembly_generation_status": "not_applicable",
    },
    "2WR8": {
        "coordinate_context": "deposited_asymmetric_unit",
        "target_assembly_id": "1",
        "assembly_oper_expression": "1,2,3",
        "assembly_asym_id_list": "A,B,C",
        "assembly_generation_status":
            "prospectively_required_not_yet_generated",
        "expected_oligomeric_details": "trimeric",
        "expected_oligomeric_count": "3",
        "expected_assembly_details":
            "author_and_software_defined_assembly",
        "expected_method_details": "PISA",
    },
    "2Q6I": {
        "coordinate_context": "deposited_asymmetric_unit",
        "target_assembly_id": "1",
        "assembly_oper_expression": "1,2,3",
        "assembly_asym_id_list": "A,B,C,D,E,F,G",
        "assembly_generation_status":
            "prospectively_required_not_yet_generated",
        "expected_oligomeric_details": "trimeric",
        "expected_oligomeric_count": "3",
        "expected_assembly_details":
            "author_and_software_defined_assembly",
        "expected_method_details": "PISA,PQS",
    },
    "1RQP": {
        "coordinate_context": "deposited_asymmetric_unit",
        "target_assembly_id": "1",
        "assembly_oper_expression": "1,2",
        "assembly_asym_id_list": "A,B,C,D,E,F,G,H,I",
        "assembly_generation_status":
            "prospectively_required_not_yet_generated",
        "expected_oligomeric_details": "hexameric",
        "expected_oligomeric_count": "6",
        "expected_assembly_details":
            "author_defined_assembly",
        "expected_method_details": "?",
    },
}


LANDMARKS = [
    {
        "structure_id": "O67940",
        "protein_accession": "O67940",
        "source_key": "O67940_AF",
        "state": "predicted",
        "assembly_policy": "AlphaFold monomer only",
        "auth_chain": "A",
        "auth_resnum": "67",
        "label_chain": "A",
        "label_resnum": "67",
        "resname": "VAL",
        "role": "V67_halogenase_column",
    },
    {
        "structure_id": "O67940",
        "protein_accession": "O67940",
        "source_key": "O67940_AF",
        "state": "predicted",
        "assembly_policy": "AlphaFold monomer only",
        "auth_chain": "A",
        "auth_resnum": "69",
        "label_chain": "A",
        "label_resnum": "69",
        "resname": "ASP",
        "role": "D69_HAT",
    },
    {
        "structure_id": "O67940",
        "protein_accession": "O67940",
        "source_key": "O67940_AF",
        "state": "predicted",
        "assembly_policy": "AlphaFold monomer only",
        "auth_chain": "A",
        "auth_resnum": "76",
        "label_chain": "A",
        "label_resnum": "76",
        "resname": "ARG",
        "role": "R76_HAT",
    },
    {
        "structure_id": "O67940",
        "protein_accession": "O67940",
        "source_key": "O67940_AF",
        "state": "predicted",
        "assembly_policy": "AlphaFold monomer only",
        "auth_chain": "A",
        "auth_resnum": "126",
        "label_chain": "A",
        "label_resnum": "126",
        "resname": "HIS",
        "role": "H126_HAT",
    },
    {
        "structure_id": "O67940",
        "protein_accession": "O67940",
        "source_key": "O67940_AF",
        "state": "predicted",
        "assembly_policy": "AlphaFold monomer only",
        "auth_chain": "A",
        "auth_resnum": "127",
        "label_chain": "A",
        "label_resnum": "127",
        "resname": "GLY",
        "role": "G127_halogenase_column",
    },

    {
        "structure_id": "2WR8",
        "protein_accession": "O58212",
        "source_key": "2WR8",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "68",
        "label_chain": "A",
        "label_resnum": "71",
        "resname": "ASP",
        "role": "D68_HAT",
    },
    {
        "structure_id": "2WR8",
        "protein_accession": "O58212",
        "source_key": "2WR8",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "75",
        "label_chain": "A",
        "label_resnum": "78",
        "resname": "ARG",
        "role": "R75_HAT",
    },
    {
        "structure_id": "2WR8",
        "protein_accession": "O58212",
        "source_key": "2WR8",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "127",
        "label_chain": "A",
        "label_resnum": "130",
        "resname": "HIS",
        "role": "H127_HAT",
    },

    {
        "structure_id": "2Q6I",
        "protein_accession": "A4X3Q0",
        "source_key": "2Q6I",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "70",
        "label_chain": "A",
        "label_resnum": "70",
        "resname": "TYR",
        "role": "Y70",
    },
    {
        "structure_id": "2Q6I",
        "protein_accession": "A4X3Q0",
        "source_key": "2Q6I",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "131",
        "label_chain": "A",
        "label_resnum": "131",
        "resname": "GLY",
        "role": "G131",
    },
]

for chain in ("A", "B", "C"):
    LANDMARKS.extend([
        {
            "structure_id": "1RQP",
            "protein_accession": "Q70GK9",
            "source_key": "1RQP",
            "state": "experimental",
            "assembly_policy": "biological assembly 1; A6 homohexamer",
            "auth_chain": chain,
            "auth_resnum": "75",
            "label_chain": chain,
            "label_resnum": "75",
            "resname": "THR",
            "role": "T75",
        },
        {
            "structure_id": "1RQP",
            "protein_accession": "Q70GK9",
            "source_key": "1RQP",
            "state": "experimental",
            "assembly_policy": "biological assembly 1; A6 homohexamer",
            "auth_chain": chain,
            "auth_resnum": "158",
            "label_chain": chain,
            "label_resnum": "158",
            "resname": "SER",
            "role": "S158",
        },
    ])


LIGAND_ATOMS = [
    {
        "structure_id": "2WR8",
        "protein_accession": "O58212",
        "source_key": "2WR8",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "1257",
        "component": "SAH",
        "atom": "C5'",
        "role": "adenosyl_C5prime",
        "measurement_role": "primary_cross_reference",
        "notes": (
            "Primary homologous adenosyl reference atom."
        ),
    },
    {
        "structure_id": "2WR8",
        "protein_accession": "O58212",
        "source_key": "2WR8",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "1257",
        "component": "SAH",
        "atom": "SD",
        "role": "SAH_sulfur",
        "measurement_role": "secondary_chemistry_specific",
        "notes": (
            "Chemistry-specific sulfur reference; not directly "
            "interchangeable with product halogen coordinates."
        ),
    },

    {
        "structure_id": "2Q6I",
        "protein_accession": "A4X3Q0",
        "source_key": "2Q6I",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "500",
        "component": "5CD",
        "atom": "C5'",
        "role": "adenosyl_C5prime",
        "measurement_role": "primary_cross_reference",
        "notes": (
            "Primary homologous adenosyl reference atom."
        ),
    },
    {
        "structure_id": "2Q6I",
        "protein_accession": "A4X3Q0",
        "source_key": "2Q6I",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "500",
        "component": "5CD",
        "atom": "CL",
        "role": "5CD_chlorine",
        "measurement_role": "secondary_chemistry_specific",
        "notes": (
            "Product chlorine coordinate."
        ),
    },
    {
        "structure_id": "2Q6I",
        "protein_accession": "A4X3Q0",
        "source_key": "2Q6I",
        "state": "experimental",
        "assembly_policy": "biological assembly 1; C3 homotrimer",
        "auth_chain": "A",
        "auth_resnum": "600",
        "component": "MET",
        "atom": "SD",
        "role": "methionine_sulfur",
        "measurement_role": "secondary_chemistry_specific",
        "notes": (
            "Methionine sulfur retained as reaction-state context."
        ),
    },
]

for chain in ("A", "B", "C"):
    LIGAND_ATOMS.extend([
        {
            "structure_id": "1RQP",
            "protein_accession": "Q70GK9",
            "source_key": "1RQP",
            "state": "experimental",
            "assembly_policy": "biological assembly 1; A6 homohexamer",
            "auth_chain": chain,
            "auth_resnum": "500",
            "component": "SAM",
            "atom": "C5'",
            "role": "adenosyl_C5prime",
            "measurement_role": "primary_cross_reference",
            "notes": (
                "Primary homologous adenosyl reference atom."
            ),
        },
        {
            "structure_id": "1RQP",
            "protein_accession": "Q70GK9",
            "source_key": "1RQP",
            "state": "experimental",
            "assembly_policy": "biological assembly 1; A6 homohexamer",
            "auth_chain": chain,
            "auth_resnum": "500",
            "component": "SAM",
            "atom": "SD",
            "role": "SAM_sulfur",
            "measurement_role": "secondary_chemistry_specific",
            "notes": (
                "Chemistry-specific SAM sulfur reference."
            ),
        },
    ])


REGISTRY_COLUMNS = [
    "record_id",
    "record_type",
    "structure_id",
    "protein_accession",
    "source_file",
    "source_sha256",
    "structure_state",
    "assembly_policy",
    "coordinate_context",
    "target_assembly_id",
    "assembly_oper_expression",
    "assembly_asym_id_list",
    "assembly_generation_status",
    "auth_chain",
    "auth_resnum",
    "label_chain",
    "label_resnum",
    "resname_or_component",
    "role_id",
    "atom_name",
    "atom_scope",
    "measurement_role",
    "altloc_state",
    "occupancy_state",
    "evidence_scope",
    "notes",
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


def read_checksum_registry(path: Path) -> dict[str, str]:
    registry: dict[str, str] = {}

    for line in path.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        parts = line.split(maxsplit=1)

        if len(parts) != 2:
            raise SystemExit(
                "STOP: malformed checksum-registry line: "
                + line
            )

        digest, filename = parts

        if filename in registry:
            raise SystemExit(
                "STOP: duplicate checksum-registry entry: "
                + filename
            )

        registry[filename] = digest

    return registry


def validate_source_checksums() -> dict[str, str]:
    if not CHECKSUM_REGISTRY.is_file():
        raise SystemExit(
            f"STOP: missing {CHECKSUM_REGISTRY}"
        )

    registered = read_checksum_registry(
        CHECKSUM_REGISTRY
    )

    observed: dict[str, str] = {}

    for key, path in SOURCES.items():

        if not path.is_file():
            raise SystemExit(
                f"STOP: missing source {key}: {path}"
            )

        digest = sha256(path)
        observed[key] = digest

        registered_digest = registered.get(
            str(path)
        )

        if registered_digest is None:
            raise SystemExit(
                "STOP: source is not checksum-registered: "
                f"{path}"
            )

        if registered_digest != digest:
            raise SystemExit(
                "STOP: source checksum mismatch: "
                f"{path}\n"
                f"registered={registered_digest}\n"
                f"observed={digest}"
            )

    return observed


def normalize_cif_scalar(value: str) -> str:
    """
    Remove mmCIF serialization quotes from a scalar value.

    Example:
        raw token:    "C5'"
        chemical ID:  C5'

    Missing-value markers such as '.' and '?' are preserved.
    """
    if len(value) >= 2:
        if (
            value[0] == value[-1]
            and value[0] in {"'", '"'}
        ):
            return value[1:-1]

    return value


def cif_atom_rows(path: Path) -> list[dict[str, str]]:
    tags = [
        "_atom_site.group_PDB",
        "_atom_site.label_atom_id",
        "_atom_site.label_alt_id",
        "_atom_site.label_comp_id",
        "_atom_site.label_asym_id",
        "_atom_site.label_seq_id",
        "_atom_site.auth_atom_id",
        "_atom_site.auth_comp_id",
        "_atom_site.auth_asym_id",
        "_atom_site.auth_seq_id",
        "_atom_site.occupancy",
        "_atom_site.B_iso_or_equiv",
    ]

    doc = gemmi.cif.read_file(
        str(path)
    )

    block = doc.sole_block()

    columns: dict[str, list[str]] = {}

    for tag in tags:
        values = list(
            block.find_values(tag)
        )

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
            f"STOP: inconsistent atom_site lengths in {path}"
        )

    n = lengths.pop()

    return [
        {
            tag: normalize_cif_scalar(columns[tag][i])
            for tag in tags
        }
        for i in range(n)
    ]


def clean_altloc(values: set[str]) -> str:
    real = sorted(
        value
        for value in values
        if value not in {
            ".",
            "?",
            "",
            " ",
            "\x00",
        }
    )

    return ",".join(real) if real else "."


def join_sorted(values) -> str:
    return ",".join(
        sorted(
            {str(value) for value in values}
        )
    )


def append_validation(
    rows,
    check_id,
    status,
    detail,
):
    rows.append({
        "check_id": check_id,
        "status": status,
        "detail": detail,
    })



def assembly_fields(structure_id: str) -> dict[str, str]:
    context = ASSEMBLY_CONTEXT[structure_id]

    return {
        "coordinate_context":
            context["coordinate_context"],
        "target_assembly_id":
            context["target_assembly_id"],
        "assembly_oper_expression":
            context["assembly_oper_expression"],
        "assembly_asym_id_list":
            context["assembly_asym_id_list"],
        "assembly_generation_status":
            context["assembly_generation_status"],
    }


def validate_selected_assemblies() -> dict[str, str]:

    validation = {}

    for structure_id in ("2WR8", "2Q6I", "1RQP"):

        expected = ASSEMBLY_CONTEXT[structure_id]

        doc = gemmi.cif.read_file(
            str(SOURCES[structure_id])
        )
        block = doc.sole_block()

        def vals(tag):
            return [
                normalize_cif_scalar(v)
                for v in block.find_values(tag)
            ]

        ids = vals("_pdbx_struct_assembly.id")
        oligomer = vals(
            "_pdbx_struct_assembly.oligomeric_details"
        )
        counts = vals(
            "_pdbx_struct_assembly.oligomeric_count"
        )
        details = vals(
            "_pdbx_struct_assembly.details"
        )
        methods = vals(
            "_pdbx_struct_assembly.method_details"
        )

        lengths = {
            len(ids),
            len(oligomer),
            len(counts),
            len(details),
            len(methods),
        }

        if len(lengths) != 1:
            raise SystemExit(
                "STOP: inconsistent assembly metadata "
                f"for {structure_id}"
            )

        target = expected["target_assembly_id"]

        indexes = [
            i
            for i, value in enumerate(ids)
            if value == target
        ]

        if len(indexes) != 1:
            raise SystemExit(
                f"STOP: assembly {target} not uniquely "
                f"resolved for {structure_id}"
            )

        i = indexes[0]

        observed = {
            "expected_oligomeric_details": oligomer[i],
            "expected_oligomeric_count": counts[i],
            "expected_assembly_details": details[i],
            "expected_method_details": methods[i],
        }

        for key, value in observed.items():
            if value != expected[key]:
                raise SystemExit(
                    f"STOP: {structure_id} {key} mismatch: "
                    f"expected={expected[key]!r} "
                    f"observed={value!r}"
                )

        gen_ids = vals(
            "_pdbx_struct_assembly_gen.assembly_id"
        )
        gen_ops = vals(
            "_pdbx_struct_assembly_gen.oper_expression"
        )
        gen_asym = vals(
            "_pdbx_struct_assembly_gen.asym_id_list"
        )

        if not (
            len(gen_ids)
            == len(gen_ops)
            == len(gen_asym)
        ):
            raise SystemExit(
                "STOP: inconsistent assembly-generation "
                f"metadata for {structure_id}"
            )

        gen_indexes = [
            i
            for i, value in enumerate(gen_ids)
            if value == target
        ]

        if len(gen_indexes) != 1:
            raise SystemExit(
                f"STOP: assembly-generation row for "
                f"{structure_id} assembly {target} "
                "is not unique."
            )

        j = gen_indexes[0]

        if (
            gen_ops[j]
            != expected["assembly_oper_expression"]
        ):
            raise SystemExit(
                f"STOP: {structure_id} operation-expression "
                "mismatch."
            )

        if (
            gen_asym[j]
            != expected["assembly_asym_id_list"]
        ):
            raise SystemExit(
                f"STOP: {structure_id} asym-id-list mismatch."
            )

        validation[structure_id] = (
            f"selected assembly={target}; "
            f"oligomeric_details={oligomer[i]}; "
            f"oligomeric_count={counts[i]}; "
            f"details={details[i]}; "
            f"method_details={methods[i]}; "
            f"oper_expression={gen_ops[j]}; "
            f"asym_id_list={gen_asym[j]}; "
            "registry coordinates remain the deposited "
            "asymmetric unit"
        )

    return validation

def main() -> None:

    if gemmi.__version__ != EXPECTED_GEMMI:
        raise SystemExit(
            f"STOP: expected Gemmi {EXPECTED_GEMMI}, "
            f"observed {gemmi.__version__}"
        )

    if REGISTRY.exists():
        raise SystemExit(
            f"STOP: output already exists: {REGISTRY}"
        )

    if VALIDATION.exists():
        raise SystemExit(
            f"STOP: output already exists: {VALIDATION}"
        )

    source_sha = validate_source_checksums()

    experimental_rows = {
        key: cif_atom_rows(SOURCES[key])
        for key in ("2WR8", "2Q6I", "1RQP")
    }

    selected_assemblies = validate_selected_assemblies()

    registry_rows = []
    validation_rows = []

    append_validation(
        validation_rows,
        "software_gemmi",
        "PASS",
        f"Gemmi {gemmi.__version__}",
    )

    for key, path in SOURCES.items():
        append_validation(
            validation_rows,
            f"checksum_{key}",
            "PASS",
            f"{path} sha256={source_sha[key]}",
        )

    # --------------------------------------------------------------
    # O67940 landmark validation
    # --------------------------------------------------------------

    af_structure = gemmi.read_structure(
        str(SOURCES["O67940_AF"])
    )

    if len(af_structure) < 1:
        raise SystemExit(
            "STOP: O67940 model contains no model."
        )

    af_model = af_structure[0]

    try:
        af_chain = af_model["A"]
    except KeyError:
        raise SystemExit(
            "STOP: O67940 chain A not found."
        )

    record_number = 1

    for spec in LANDMARKS:

        source_path = SOURCES[
            spec["source_key"]
        ]

        if spec["structure_id"] == "O67940":

            matches = [
                residue
                for residue in af_chain
                if (
                    residue.seqid.num
                    == int(spec["auth_resnum"])
                )
            ]

            if len(matches) != 1:
                raise SystemExit(
                    "STOP: O67940 landmark "
                    f"{spec['role']} not uniquely found."
                )

            residue = matches[0]

            if residue.name != spec["resname"]:
                raise SystemExit(
                    "STOP: O67940 landmark identity "
                    f"mismatch for {spec['role']}."
                )

            atoms = sorted(
                atom.name.strip()
                for atom in residue
            )

            altlocs = {
                atom.altloc
                for atom in residue
            }

            # AlphaFold PDB B-factor stores pLDDT,
            # not experimental occupancy/B-factor uncertainty.
            occupancies = sorted({
                f"{atom.occ:.2f}"
                for atom in residue
            })

            altloc_state = clean_altloc(
                altlocs
            )

            occupancy_state = ",".join(
                occupancies
            )

            if altloc_state != ".":
                raise SystemExit(
                    "STOP: unexpected O67940 landmark "
                    f"altloc for {spec['role']}: "
                    f"{altloc_state}"
                )

        else:

            rows = experimental_rows[
                spec["structure_id"]
            ]

            matches = [
                row
                for row in rows
                if (
                    row["_atom_site.group_PDB"] == "ATOM"
                    and
                    row["_atom_site.auth_asym_id"]
                    == spec["auth_chain"]
                    and
                    row["_atom_site.auth_seq_id"]
                    == spec["auth_resnum"]
                )
            ]

            if not matches:
                raise SystemExit(
                    "STOP: experimental landmark missing: "
                    f"{spec}"
                )

            auth_names = {
                r["_atom_site.auth_comp_id"]
                for r in matches
            }

            label_names = {
                r["_atom_site.label_comp_id"]
                for r in matches
            }

            label_chains = {
                r["_atom_site.label_asym_id"]
                for r in matches
            }

            label_nums = {
                r["_atom_site.label_seq_id"]
                for r in matches
            }

            if auth_names != {
                spec["resname"]
            }:
                raise SystemExit(
                    "STOP: auth residue mismatch: "
                    f"{spec}"
                )

            if label_names != {
                spec["resname"]
            }:
                raise SystemExit(
                    "STOP: label residue mismatch: "
                    f"{spec}"
                )

            if label_chains != {
                spec["label_chain"]
            }:
                raise SystemExit(
                    "STOP: label-chain mismatch: "
                    f"{spec}; observed={label_chains}"
                )

            if label_nums != {
                spec["label_resnum"]
            }:
                raise SystemExit(
                    "STOP: label-number mismatch: "
                    f"{spec}; observed={label_nums}"
                )

            atoms = sorted({
                r["_atom_site.auth_atom_id"]
                for r in matches
            })

            altloc_state = clean_altloc({
                r["_atom_site.label_alt_id"]
                for r in matches
            })

            occupancy_state = join_sorted(
                r["_atom_site.occupancy"]
                for r in matches
            )

            if altloc_state != ".":
                raise SystemExit(
                    "STOP: unexpected landmark altloc: "
                    f"{spec}; {altloc_state}"
                )

            if occupancy_state != "1.00":
                raise SystemExit(
                    "STOP: unexpected landmark occupancy: "
                    f"{spec}; {occupancy_state}"
                )

        registry_rows.append({
            "record_id": f"LGI{record_number:04d}",
            "record_type": "landmark",
            "structure_id": spec["structure_id"],
            "protein_accession": spec[
                "protein_accession"
            ],
            "source_file": str(source_path),
            "source_sha256": source_sha[
                spec["source_key"]
            ],
            "structure_state": spec["state"],
            "assembly_policy": spec[
                "assembly_policy"
            ],
            **assembly_fields(spec["structure_id"]),
            "auth_chain": spec["auth_chain"],
            "auth_resnum": spec["auth_resnum"],
            "label_chain": spec["label_chain"],
            "label_resnum": spec["label_resnum"],
            "resname_or_component": spec[
                "resname"
            ],
            "role_id": spec["role"],
            "atom_name": "",
            "atom_scope": ",".join(atoms),
            "measurement_role": "mechanistic_landmark",
            "altloc_state": altloc_state,
            "occupancy_state": occupancy_state,
            "evidence_scope": (
                "predicted_coordinate"
                if spec["state"] == "predicted"
                else "experimental_coordinate"
            ),
            "notes": (
                "AlphaFold PDB numbering."
                if spec["structure_id"] == "O67940"
                else
                "Author/PDB residue numbering is primary; "
                "mmCIF label numbering retained explicitly."
            ),
        })

        record_number += 1

    for structure_id in ("2WR8", "2Q6I", "1RQP"):
        append_validation(
            validation_rows,
            f"selected_assembly_{structure_id}",
            "PASS",
            selected_assemblies[structure_id],
        )

    append_validation(
        validation_rows,
        "landmark_records",
        "PASS",
        f"{len(LANDMARKS)} landmark records validated",
    )

    # --------------------------------------------------------------
    # Ligand atom validation
    # --------------------------------------------------------------

    registered_ligand_keys = set()

    for spec in LIGAND_ATOMS:

        rows = experimental_rows[
            spec["structure_id"]
        ]

        matches = [
            row
            for row in rows
            if (
                row["_atom_site.group_PDB"]
                == "HETATM"
                and
                row["_atom_site.auth_asym_id"]
                == spec["auth_chain"]
                and
                row["_atom_site.auth_seq_id"]
                == spec["auth_resnum"]
                and
                row["_atom_site.auth_comp_id"]
                == spec["component"]
                and
                row["_atom_site.auth_atom_id"]
                == spec["atom"]
            )
        ]

        if len(matches) != 1:
            raise SystemExit(
                "STOP: selected ligand atom is not "
                "uniquely present: "
                f"{spec}; observed={len(matches)}"
            )

        row = matches[0]

        altloc_state = clean_altloc({
            row["_atom_site.label_alt_id"]
        })

        occupancy_state = (
            row["_atom_site.occupancy"]
        )

        if altloc_state != ".":
            raise SystemExit(
                "STOP: unexpected selected ligand "
                f"altloc: {spec}"
            )

        if occupancy_state != "1.00":
            raise SystemExit(
                "STOP: unexpected selected ligand "
                f"occupancy: {spec}; "
                f"{occupancy_state}"
            )

        ligand_key = (
            spec["structure_id"],
            spec["auth_chain"],
            spec["auth_resnum"],
            spec["component"],
            spec["atom"],
        )

        if ligand_key in registered_ligand_keys:
            raise SystemExit(
                "STOP: duplicate ligand atom "
                f"specification: {ligand_key}"
            )

        registered_ligand_keys.add(
            ligand_key
        )

        registry_rows.append({
            "record_id": f"LGI{record_number:04d}",
            "record_type": "ligand_atom",
            "structure_id": spec["structure_id"],
            "protein_accession": spec[
                "protein_accession"
            ],
            "source_file": str(
                SOURCES[spec["source_key"]]
            ),
            "source_sha256": source_sha[
                spec["source_key"]
            ],
            "structure_state": spec["state"],
            "assembly_policy": spec[
                "assembly_policy"
            ],
            **assembly_fields(spec["structure_id"]),
            "auth_chain": spec["auth_chain"],
            "auth_resnum": spec["auth_resnum"],
            "label_chain": row[
                "_atom_site.label_asym_id"
            ],
            "label_resnum": row[
                "_atom_site.label_seq_id"
            ],
            "resname_or_component": spec[
                "component"
            ],
            "role_id": spec["role"],
            "atom_name": spec["atom"],
            "atom_scope": "single_atom",
            "measurement_role": spec[
                "measurement_role"
            ],
            "altloc_state": altloc_state,
            "occupancy_state": occupancy_state,
            "evidence_scope": "experimental_coordinate",
            "notes": spec["notes"],
        })

        record_number += 1

    append_validation(
        validation_rows,
        "ligand_atom_records",
        "PASS",
        f"{len(LIGAND_ATOMS)} ligand atom records validated",
    )

    # --------------------------------------------------------------
    # Confidence sources
    # --------------------------------------------------------------

    pae_path = SOURCES["O67940_PAE"]

    with pae_path.open(
        encoding="utf-8"
    ) as handle:
        pae_obj = json.load(handle)

    if not (
        isinstance(pae_obj, list)
        and len(pae_obj) == 1
        and isinstance(pae_obj[0], dict)
        and "predicted_aligned_error"
        in pae_obj[0]
    ):
        raise SystemExit(
            "STOP: unexpected O67940 PAE JSON schema."
        )

    pae_matrix = pae_obj[0][
        "predicted_aligned_error"
    ]

    if not (
        isinstance(pae_matrix, list)
        and len(pae_matrix) == 251
        and all(
            isinstance(row, list)
            and len(row) == 251
            for row in pae_matrix
        )
    ):
        raise SystemExit(
            "STOP: O67940 PAE matrix is not 251 x 251."
        )

    registry_rows.append({
        "record_id": f"LGI{record_number:04d}",
        "record_type": "confidence_source",
        "structure_id": "O67940",
        "protein_accession": "O67940",
        "source_file": str(
            SOURCES["O67940_AF"]
        ),
        "source_sha256": source_sha[
            "O67940_AF"
        ],
        "structure_state": "predicted",
        "assembly_policy": "AlphaFold monomer only",
        **assembly_fields("O67940"),
        "auth_chain": "A",
        "auth_resnum": "",
        "label_chain": "",
        "label_resnum": "",
        "resname_or_component": "",
        "role_id": "pLDDT_source",
        "atom_name": "",
        "atom_scope": "landmark_residue_atoms",
        "measurement_role": "confidence_context",
        "altloc_state": "",
        "occupancy_state": "",
        "evidence_scope": "AlphaFold_prediction_confidence",
        "notes": (
            "Per-residue pLDDT is stored in the "
            "AlphaFold PDB B-factor field."
        ),
    })

    record_number += 1

    registry_rows.append({
        "record_id": f"LGI{record_number:04d}",
        "record_type": "confidence_source",
        "structure_id": "O67940",
        "protein_accession": "O67940",
        "source_file": str(pae_path),
        "source_sha256": source_sha[
            "O67940_PAE"
        ],
        "structure_state": "predicted",
        "assembly_policy": "AlphaFold monomer only",
        **assembly_fields("O67940"),
        "auth_chain": "",
        "auth_resnum": "",
        "label_chain": "",
        "label_resnum": "",
        "resname_or_component": "",
        "role_id": "PAE_source",
        "atom_name": "",
        "atom_scope": "251x251_matrix",
        "measurement_role": "confidence_context",
        "altloc_state": "",
        "occupancy_state": "",
        "evidence_scope": "AlphaFold_prediction_confidence",
        "notes": (
            "Directed PAE values will be extracted "
            "only during the quantitative analysis."
        ),
    })

    append_validation(
        validation_rows,
        "pae_matrix_shape",
        "PASS",
        "O67940 PAE matrix validated as 251 x 251; "
        "no landmark-specific PAE values inspected",
    )

    # --------------------------------------------------------------
    # Registry-level validation
    # --------------------------------------------------------------

    record_ids = [
        row["record_id"]
        for row in registry_rows
    ]

    if len(record_ids) != len(set(record_ids)):
        raise SystemExit(
            "STOP: duplicate record_id values."
        )

    expected_total = (
        len(LANDMARKS)
        + len(LIGAND_ATOMS)
        + 2
    )

    if len(registry_rows) != expected_total:
        raise SystemExit(
            "STOP: registry row-count mismatch: "
            f"expected={expected_total} "
            f"observed={len(registry_rows)}"
        )

    # Explicitly document exclusions discovered in
    # the ligand inventory but not selected as analysis
    # references.
    append_validation(
        validation_rows,
        "non_measurement_components_2Q6I",
        "PASS",
        "PEG601, PEG602 and PEG603 intentionally excluded "
        "from the mechanistic ligand registry",
    )

    append_validation(
        validation_rows,
        "registry_row_count",
        "PASS",
        f"{len(registry_rows)} total registry rows",
    )

    # --------------------------------------------------------------
    # Write outputs
    # --------------------------------------------------------------

    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with REGISTRY.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=REGISTRY_COLUMNS,
            delimiter="\t",
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(
            registry_rows
        )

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

    print(
        f"WROTE: {REGISTRY}"
    )
    print(
        f"WROTE: {VALIDATION}"
    )

    print(
        f"landmark_records={len(LANDMARKS)}"
    )
    print(
        f"ligand_atom_records={len(LIGAND_ATOMS)}"
    )
    print(
        "confidence_source_records=2"
    )
    print(
        f"total_registry_records={len(registry_rows)}"
    )

    print(
        f"registry_sha256={sha256(REGISTRY)}"
    )
    print(
        f"validation_sha256={sha256(VALIDATION)}"
    )

    print(
        "PASS: local-geometry input registry "
        "generated without calculating geometry."
    )


if __name__ == "__main__":
    main()
