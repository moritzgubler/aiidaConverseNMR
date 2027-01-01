# aiida-qe-converse

AiiDA calculations, parsers, and workflows for NMR shielding and electric
field-gradient (EFG) / NQR parameters using QE-CONVERSE. The AiiDA app
integration is maintained separately in
[aiidalab-qe-converse](https://github.com/aiidalab/aiidalab-qe-converse).

## Requirements

- Python 3.10 or newer
- AiiDA Core 2.8 or newer, before version 3
- aiida-quantumespresso 4.17 or newer, before version 6
- AiiDA `Code` nodes configured for `pw.x` and the relevant QE-CONVERSE
  executable(s)

QE-CONVERSE executables are not installed or built by this package. Users are
responsible for compiling them for their target systems. Consult the
[QE-CONVERSE build instructions](https://github.com/mammasmias/QE-CONVERSE)
and the code configuration examples in [`examples/codes/merlin`](examples/codes/merlin).

## Installation

Install the package in the Python environment used by the AiiDA profile:

```shell
pip install aiida-qe-converse
```

For development:

```shell
pip install -e ".[tests,simulator]"
pytest
```

## Pseudopotentials

GIPAW pseudopotentials are included in the distribution and can be imported
into the current AiiDA profile:

```shell
aiida-qe-converse-setup pseudos
```

The command imports the `gipaw_PBE` and `gipaw_PBEsol` families. The
`--pseudo-dir` option can be used to select a different local copy.

## Workflows and codes

The `qeconverse.nmr_converse` workflow uses `pw.x` and `qe-converse.x`.
The `qeconverse.efg` workflow uses `pw.x` and `qe-efg.x`. Each executable must
be registered as an AiiDA code on the computer where it will run. Example
`verdi code create` configuration files are provided for Merlin7 as a starting
point; their paths and modules are site-specific and must be adjusted.

The NMR workflow computes shielding tensors for selected sites. The EFG
workflow computes tensors for all sites in one `qe-efg.x` run; site selection
in the app affects reporting, not the underlying calculation.

See the [documentation](docs/index.md) for workflow, provisioning, and
development details.
