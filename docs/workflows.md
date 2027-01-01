# Workflows

## NMR shielding

The `qeconverse.nmr_converse` workflow runs a `pw.x` SCF with symmetry and
inversion disabled, then submits three `qe-converse.x` calculations for each
target atom to assemble its shielding tensor. It reports the tensor and
isotropic shielding.

## EFG and quadrupolar parameters

The `qeconverse.efg` workflow runs a symmetry-preserving `pw.x` SCF followed by
one `qe-efg.x` calculation for all sites. The `target_atoms` input only marks
sites of interest in the output; the EFG calculation itself is not restricted
to those sites.

The EFG tensor is independent of nuclear quadrupole moment `Q` and spin `I`.
The postprocessing utilities derive `eta`, `Cq`, and `nu_Q` from the stored
tensor. Nuclear moments use `1e-30 m^2`; `nu_Q` is defined only for `I >= 1`.

## Protocols and pseudopotentials

Both workflows provide `fast`, `moderate`, and `precise` protocols. The app
also maps its `balanced` and `stringent` protocol names to `moderate` and
`precise`. Calculations require norm-conserving GIPAW pseudopotentials; the
NMR/EFG app plugin exposes the locally imported `gipaw_PBE` and `gipaw_PBEsol`
families.

Each workflow accepts a shared `options` input for CalcJob resources. Optional
`pw_options` and `converse_options` (NMR) or `efg_options` (EFG) replace the
shared options for the corresponding stage. The protocol builders accept the
same optional dictionaries, and `pw_parallelization` can configure pw.x
parallelization. When stage options are omitted, both stages retain the shared
protocol options. A code's explicit MPI setting determines its `withmpi` option.
