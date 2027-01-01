# aiida-qe-converse contributor guide

This repository contains the AiiDA backend for QE-CONVERSE calculations and
the independent quadrupolar spectrum simulator. The AiiDAlab QE integration is
maintained in the separate `aiidalab-qe-converse` repository.

## Project layout

- `src/aiida_qe_converse/calculations/`: `CalcJob` implementations for
  `qe-converse.x` and `qe-efg.x`.
- `src/aiida_qe_converse/parsers/`: output parsers and AiiDA-independent EFG
  parsing helpers.
- `src/aiida_qe_converse/workflows/`: NMR and EFG workflows, shared protocol
  and pseudo lookup helpers, and restart workchains.
- `src/aiida_qe_converse/nuclear.py`: isotope data and species-to-array
  mapping for `q_efg` and `i_efg`.
- `src/aiida_qe_converse/postprocessing/`: EFG analysis, quadrupolar spectrum
  calculations, and CSV serialization.
- `app_simulator/`: standalone user-input quadrupolar simulator. It is not a
  QE app plugin and should not import AiiDA or AiiDAlab QE modules.
- `pseudos/`: packaged GIPAW pseudopotential files.
- `examples/codes/merlin/`: site-specific example AiiDA code configuration.
- `tests/`: unit tests; most do not require a configured AiiDA profile or QE.
- `docker/`: development/deployment image configuration.

## Workflow behavior and physics invariants

- NMR uses `pw.x` with `nosym=True` and `noinv=True`, then three
  `qe-converse.x` calculations per selected atom to assemble its shielding
  tensor. Isotropic shielding is one third of the tensor trace.
- EFG uses a symmetry-preserving `pw.x` SCF followed by one `qe-efg.x`
  calculation for all sites. `target_atoms` only filters reporting; it does not
  limit the EFG calculation.
- The external QE-CONVERSE codes are not installed by this Python package.
  Users compile the required executables for the target environment and
  register the codes with AiiDA. QE-CONVERSE currently targets QE 7.5; refer to
  its upstream build instructions and the example code YAMLs.
- `qe-efg.x` indexes `q_efg`/`i_efg` by `ATOMIC_SPECIES` order. The helper in
  `nuclear.py` must match the ordering written by
  aiida-quantumespresso. Preserve and test that mapping when changing species
  handling.
- `Q` is expressed in `1e-30 m^2`; `Q=0` suppresses `Cq`, and `nu_Q` is only
  defined for spin `I >= 1`. The EFG tensor itself is independent of `Q` and
  `I`; derived quadrupolar values can be recomputed from the stored tensor.
- Spectrum routines use MHz and EFG routines use Ha/bohr². The standalone
  simulator converts frequency axes to kHz only at the display boundary.

## Postprocessing details

- `postprocessing/quadrupolar_spectrum.py` is the shared source of truth for
  powder averaging, single-crystal transition lines, and line broadening.
  Powder averaging uses equal-solid-angle sampling or Lebedev quadrature;
  transition intensities are orientation-independent. Keep calculation
  frequencies and broadening in MHz.
- `postprocessing/efg_analysis.py` symmetrizes tensors before diagonalization
  and orders principal values by increasing absolute magnitude, so
  `|Vzz| >= |Vyy| >= |Vxx|`. `eta = (Vxx - Vyy) / Vzz`.
- The `Cq` conversion constant and expression in `cq_nuq_from_vzz` must remain
  consistent with QE-CONVERSE's `src/efg.f90`. For `Q=0`, `Cq` is undefined;
  `nu_Q = 3 Cq / (2 I (2 I - 1))` is defined only for `I >= 1`.
- `postprocessing/spectrum_export.py::spectrum_csv` serializes plotted
  values, not an independent recomputation. Keep its header, per-spectrum
  column names, and display-unit conversions consistent with the figures.
- Nuclear `Q` data are based on Pyykkö's recommended ground-state moments;
  spin and gyromagnetic-ratio data follow the cited IUPAC recommendations in
  `nuclear.py`. Do not substitute excited-state moments.

## Pseudopotentials

The `gipaw_PBE` and `gipaw_PBEsol` UPFs are shipped under `pseudos/` and
included in built distributions. `aiida-qe-converse-setup pseudos` imports
those families into the active AiiDA profile. Preserve a local source-checkout
path as well as a wheel-install path when changing pseudo discovery or
packaging. `stringent_PBE` is not imported by the current provisioning command.

## Standalone simulator

The simulator accepts experimental/user-entered quantities and does not run
DFT. Keep its numerical core in `app_simulator/core.py` independent of widget
code; its widget and shared plotting helpers live in the same root-level
package. Physics routines belong in `postprocessing/` so the simulator and
workflow results use the same implementation. Keep the optional GUI
dependencies (`ipywidgets`, Plotly, and anywidget) separate from the backend's
required AiiDA dependencies.

- The editable coupling pair is `Cq` and `nu_Q`; keep `Cq` as the source of
  truth when spin `I` changes and disable the conversion when `I < 1`.
- The simulator must not import `aiida`, `aiidalab_qe`, or
  `aiidalab_widgets_base`. Plotly should be imported lazily by plotting
  helpers, and figures must be inserted into the widget tree as
  `go.FigureWidget` rather than emitted with `display()`.
- `quadrupolar_simulator.ipynb`, `start.md`, `post_install`, and the
  `[aiidalab]` metadata in `setup.cfg` make the root-level simulator launchable
  as a standalone AiiDAlab home app. Keep `setup.cfg` and `metadata.json`
  synchronized.

## Docker notes

The Docker image is a local integration/development environment, not the
installation mechanism for external codes on users' clusters. Its compose
build context is the repository root so it can include the package, pseudos,
and example files. The simulator home-page tile is still described by the
`[aiidalab]` section in `setup.cfg`; keep it synchronized with `metadata.json`.
When changing the package layout, check the Docker editable install, pseudo
provisioning path, and simulator tile startup hook.

- The image compiles a local QE 7.5 / QE-CONVERSE stack for integration
  testing, while regular plugin users compile and register their own external
  codes. The Merlin YAMLs are AiiDA CLI format and are not the QE app's
  resource-registry schema.
- The startup hook registers codes and imports GIPAW groups, creates the
  standalone simulator app link, and configures the image's `localhost`
  computer. Those values are specific to the container; do not make them
  generic assumptions in backend workflows.
- The Docker image currently does not install the separately distributed
  `aiidalab-qe-converse` frontend. Its QE app instance therefore has no NMR or
  EFG panels until that package is installed separately.

## Development and tests

Install the backend, its optional simulator dependencies, and test tools with:

```shell
pip install -e ".[tests,simulator]"
pytest
```

Build and inspect both wheel and source distribution when changing package
contents, especially the bundled UPFs. Add focused tests for changed behavior.
No test should require a live QE executable unless it is explicitly an
integration test.

Use the documentation under `docs/` for user-facing installation and workflow
guidance. Keep the code examples for external code registration clear that
paths, modules, and scheduler settings are site-specific.
