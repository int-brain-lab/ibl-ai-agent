## Purpose
Route raw Neuropixels and SpikeGLX tasks to the right API family from the `int-brain-lab/ibl-neuropixel` repository.

## How to use this reference
1. Decide whether the task is raw preprocessing or downstream analysis.
2. If it is raw preprocessing, use the workflow classes below.
3. Consult `neuropixel_function_signatures.md` for exact callable names and signatures.
4. Only hand off to `ibl-load` or `ibl-analyze` after the output is analysis-ready.

## Routing map

### Raw SpikeGLX file access
Use when the task needs direct reads from `.ap.bin`, `.lf.bin`, `.ap.cbin`, or related SpikeGLX files.

Prefer:
- `spikeglx.Reader`

Use this for:
- opening recordings
- reading chunked time windows
- querying metadata such as sample rate or sync channels

### Lossless compression and cbin conversion
Use when the task is about reducing disk footprint or converting raw binaries to compressed chunks.

Prefer:
- `spikeglx.Reader.compress_file`

Policy:
- Use the reader-native compression workflow before custom archive logic.

### Compressed LFP access (lfpack / BWM LFP dataset)
Use when the task reads the lossy-compressed LFP `.h5` store (e.g. the 699-recording BWM LFP dataset,
`lf_compressed_all_bwm.h5`, registered as `bwm_lfp` — see `skills/ibl-load/references/bwm_runtime_policy.md`) rather than raw `.lf.bin`.

Prefer:
- `lfpack.LFPackReader` — a drop-in for `spikeglx.Reader`; decompresses chunks on demand (SVD + wavelet-packet).

Use this for:
- opening one recording by `pid`: `LFPackReader(h5, recording=pid, scale=0)`
- chunked, memory-safe reads: `sr[s0:s1, :]` → `(n_samples, nc)` float32 volts (never loads the whole file)
- `bin_channels=4` to sum adjacent channels (384 to 96 bins; 96 to 24 bins) for brainwide sweeps
- session-clock alignment via `sr.times` when `sr.t0` is finite; per-channel region/coords via `sr.channels`; PID list via `LFPackReader.recordings(h5)`
- time-resolved band power (delta to gamma envelopes, LFP regimes): `skills/ibl-neuropixel/references/lfp_band_power.md`

`lfpack` is an optional extra (`ibl-ai-agent[lfp]`), not installed by default. Before first use,
check whether `import lfpack` succeeds; if not, tell the user and offer to run
`UV_CACHE_DIR=.uv-cache uv sync --extra lfp` before proceeding, rather than silently failing or
falling back to raw `spikeglx.Reader` on the uncompressed `.lf.bin`.

Policy:
- lfpack self-documents — consult its own docs rather than restating the API: <https://int-brain-lab.github.io/lfpack/>
  (`how-to/bwm-dataset`, `how-to/binned-reads`, `reference/LFPackReader`) or `help(lfpack.LFPackReader)`.
- Align to trial/spike times with `sr.times` only after checking that `sr.t0` is
  finite. For the seven unsynchronized recordings, `sr.times` is
  recording-relative and cannot be aligned to session-clock events directly.
- Use `sr.saturation_mask` or `sr.saturation_times()` to exclude ADC-clipped
  stretches. Muting happens before lossy compression, so decompressed samples
  within marked stretches are not guaranteed to equal zero.

### Destriping raw AP/LFP data
Use when the task is about line-noise/common-mode cleanup on raw probe traces before inspection or sorting.

Prefer:
- `ibldsp.voltage.destripe`

Use this for:
- in-memory chunk destriping
- comparing raw vs cleaned traces
- feeding cleaned chunks into viewers or downstream preprocessing

### Batch decompress + destripe workflows
Use when the task is about converting a compressed or raw file into a destriped output file on disk.

Prefer:
- `ibldsp.voltage.decompress_destripe_cbin`

Use this for:
- file-to-file destriping
- multiprocessing destriping pipelines

### Raw trace visualization
Use when the user wants to inspect raw or destriped traces interactively or via quick plots.

Prefer:
- `ibldsp.plots.voltageshow`
- `viewephys.gui.viewephys`

Policy:
- Use lightweight plotting for scripted checks.
- Use `viewephys` for interactive trace inspection when an actual viewer is needed.

### Probe-version-aware preprocessing
Use when the task mentions Neuropixels 1.0 vs 2.0 or needs explicit probe-version handling.

Prefer:
- repo-native `spikeglx` and `ibldsp` functions with explicit `neuropixel_version` or reader metadata

Policy:
- Do not hard-code NP1 assumptions into NP2 workflows.
- Carry probe version through preprocessing calls when the function supports it.

### Waveform or raw chunk extraction for downstream QC
Use when the task needs a bounded raw snippet rather than a full file transform.

Prefer:
- `spikeglx.Reader` slicing
- `brainbox.io.spikeglx.extract_waveforms` when the task is waveform-centric rather than file-centric

## Channel coordinate convention (`axial_um`)

`axial_um` is the distance in µm from the **tip** of the probe shank — the SpikeGLX convention.

| `axial_um` value | meaning |
|-----------------|---------|
| small (≈ 0) | closest to tip → **deepest** in the brain (lower region) |
| large (≈ 3840 for NP1) | far from tip → **most superficial** (upper region) |

Consequence for depth-ordered operations: sorting ascending by `axial_um` and stepping with `shift(-1)` moves from **deeper → shallower** (lower → upper). Label axes accordingly:
- rows / `from` (smaller `axial_um`) → **lower region**
- columns / `to` (larger `axial_um`) → **upper region**

## Decision rule
- If the user starts from raw files, use `ibl-neuropixel`.
- If the user starts from loaded spikes/clusters/trials, skip this skill and use `ibl-load` plus `ibl-analyze`.
- Do not turn a scientific question into a raw preprocessing workflow unless the required information is absent from analysis-ready data.
