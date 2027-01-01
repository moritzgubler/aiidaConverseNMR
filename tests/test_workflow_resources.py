"""Regression tests for workflow protocols and per-stage resources."""

from types import SimpleNamespace

import pytest
from aiida import orm
from aiida.engine.utils import instantiate_process
from aiida.manage import get_manager

pytest_plugins = ["aiida.tools.pytest_fixtures"]


@pytest.fixture
def workflow_inputs(aiida_code_installed, monkeypatch):
    from aiida_qe_converse.workflows import common

    monkeypatch.setattr(common, "lookup_pseudos", lambda structure, family: {})
    structure = orm.StructureData(cell=[[4, 0, 0], [0, 4, 0], [0, 0, 4]])
    structure.append_atom(position=(0, 0, 0), symbols="Si")
    pw = aiida_code_installed(default_calc_job_plugin="quantumespresso.pw", with_mpi=True)
    converse = aiida_code_installed(default_calc_job_plugin="qeconverse", with_mpi=False)
    efg = aiida_code_installed(default_calc_job_plugin="qeefg", with_mpi=False)
    return structure, pw, converse, efg


@pytest.mark.parametrize(("alias", "canonical"), [("balanced", "moderate"), ("stringent", "precise")])
def test_nmr_protocol_aliases(workflow_inputs, alias, canonical):
    from aiida_qe_converse.workflows.nmr_converse_workchain import NmrConverseWorkChain

    structure, pw, converse, _ = workflow_inputs
    kwargs = {"pw_code": pw, "converse_code": converse, "structure": structure}
    aliased = NmrConverseWorkChain.get_builder_from_protocol(protocol=alias, **kwargs)
    original = NmrConverseWorkChain.get_builder_from_protocol(protocol=canonical, **kwargs)
    assert aliased.scf_parameters.get_dict() == original.scf_parameters.get_dict()
    assert aliased.options.get_dict() == original.options.get_dict()
    assert aliased.kpoints_distance.value == original.kpoints_distance.value


@pytest.mark.parametrize("kind", ["nmr", "efg"])
@pytest.mark.parametrize("separate", [True, False])
def test_submissions_use_stage_options_and_parallelization(workflow_inputs, monkeypatch, kind, separate):
    from aiida_qe_converse.workflows.efg_workchain import EfgWorkChain
    from aiida_qe_converse.workflows.nmr_converse_workchain import NmrConverseWorkChain

    structure, pw, converse, efg = workflow_inputs
    pw_options = {
        "resources": {"num_machines": 2, "num_mpiprocs_per_machine": 4, "num_cores_per_mpiproc": 2},
        "max_wallclock_seconds": 5000,
    }
    property_options = {
        "resources": {"num_machines": 1, "num_mpiprocs_per_machine": 1, "num_cores_per_mpiproc": 1},
        "max_wallclock_seconds": 8000,
    }
    process_class = NmrConverseWorkChain if kind == "nmr" else EfgWorkChain
    property_code = converse if kind == "nmr" else efg
    property_name = "converse" if kind == "nmr" else "efg"
    kwargs = {
        "pw_code": pw,
        f"{property_name}_code": property_code,
        "structure": structure,
        "pw_parallelization": {"npool": 2},
    }
    if separate:
        kwargs.update(pw_options=pw_options, **{f"{property_name}_options": property_options})
    builder = process_class.get_builder_from_protocol(**kwargs)
    shared_options = builder.options.get_dict()
    process = instantiate_process(get_manager().get_runner(), builder)
    submissions = []

    def submit(process_class, **inputs):
        submissions.append(inputs)
        return SimpleNamespace(pk=len(submissions))

    monkeypatch.setattr(process, "submit", submit)
    process.setup()
    process.run_scf()
    process.ctx.scf_remote_folder = orm.RemoteData(computer=pw.computer, remote_path="/tmp/scf")
    if kind == "nmr":
        process.run_converse_calculations()
    else:
        process.run_efg()

    scf = submissions[0]["pw"]
    stage = submissions[1]["qeconverse" if kind == "nmr" else "qeefg"]
    assert scf["metadata"]["options"] == {**(pw_options if separate else shared_options), "withmpi": True}
    assert stage["metadata"]["options"] == {
        **(property_options if separate else shared_options), "withmpi": False
    }
    assert scf["parallelization"].get_dict() == {"npool": 2}
