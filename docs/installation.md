# Installation

Install the package in the Python environment used by the AiiDA profile:

```shell
pip install aiida-qe-converse
```

QE-CONVERSE executables are external programs. Compile QE 7.5 and
QE-CONVERSE for the target computer using the
[upstream build instructions](https://github.com/mammasmias/QE-CONVERSE), then
register `pw.x`, `qe-converse.x`, and/or `qe-efg.x` as AiiDA codes. The
site-specific [Merlin examples](https://github.com/moritzgubler/aiidaConverseNMR/tree/main/examples/codes/merlin)
illustrate the code configuration format.

GIPAW pseudopotentials are packaged with this distribution. Import the
available families into the current profile with:

```shell
aiida-qe-converse-setup pseudos
```

Use `--pseudo-dir` to import from another local directory. The command does
not download pseudo data or install external codes.
