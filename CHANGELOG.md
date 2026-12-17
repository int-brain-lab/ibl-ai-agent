# Changelog

All notable changes to the IBL AI Agent are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project adheres to [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

### Added
- `ibl-neuropixel` reference `lfp_band_power.md`: time-resolved LFP band power
  (band-pass + log Hilbert envelope) on `bwm_lfp`, and how its bands differ
  from the ephys-atlas `BANDS`.
- `docs/bwm/ephys.md` defines the unit QC `label` (IBL 3-test score, not
  Kilosort's `ks2_label`), its `bitwise_fail` bits and the 1.2.1 counts.
- `bwm_behavior` dataset version 2.0.0 with wheel recovery for all 459 sessions
  and Lightning Pose preferred over DeepLabCut per camera.
- `bwm_lfp` dataset version 1.0.0 (standard-compression tier only): opt-in
  download/registration via `scripts/download_datasets.py --lfp`, plugged
  into the standard `data_locations`/`schema.yaml` dataset registry, plus
  `ibl-neuropixel`/`ibl-load` skill guidance for `lfpack.LFPackReader`.
  `lfpack` is an optional `lfp` extra, not a core dependency.
- `scripts/validate_bwm_lfp_release.py`: release validator for `bwm_lfp`
  archives, mirroring `validate_bwm_ephys_release.py`'s role.
See `CHANGELOG_DATA.md` for further details.
- `ibl-report` skill now includes "Statistical information" section with journal-style table of statistical tests used in analyses.
- Data-offline mode: setting `IBL_AGENT_DATA_OFFLINE=1` will use local datasets without having to download. If data is missing from local, the agent will ask the user to provide it. Applies to agent workflow; the experimental `ask` runtime is not offline-aware.
- `ibl-submit` skill (start a message with `ibl-submit`; it is not a slash command) and `ibl-ai-agent submit` command: send a message (feedback or a bug
  report) to the IBL maintainers through the IBL AI Agent server, and only if asked, this
  session's chat (`--transcript`, or `--messages A-B` for a range), the rendered report
  (`--report`) and its `report.qmd` (`--report-source`). `submit` redacts secrets (best effort),
  checks the report, saves a draft in `submissions/` and shows everything that will be sent,
  in an HTML preview when there is a chat or a report (the report rendered with its scripts
  turned off, and as source); only `submit --send <draft>` sends, and it refuses a draft changed
  after it was built or built for another server. A report is published on
  https://iblagent.iblcore.org only with `--allow-publishing`, which the skill passes only when
  the user agrees. New dependency: `requests`.
- The report check (GitHub Pages publishing and `ibl-submit`) now blocks text files it can't
  read or that are over 50 MB, and files that link outside the report folder.

### Changed
- Scoped agent preflight and skill loading by task, reconciled download consent,
  and aligned scientific artifacts with the configured project root and a dedicated
  publishable `report/` directory. Clarified agent requirements and repaired stale
  guidance references; extended local reference checks. Narrowed BWM reference
  routing and skill descriptions, and defined completion within authorized stages.
  Scientific approval gates and publisher behavior are preserved.
- `scripts/download_datasets.py`: `bwm_behavior` archive updated to version 2.0.0
  (new filename, SHA1, and URL).
- `bwm_ephys` passive preflight now queries the remote per-session manifest,
  fetches locally missing files that are actually available, and records genuine
  remote absence separately from query or download failures.
- `scripts/download_datasets.py`: `bwm_ephys` archive updated to version 1.2.1
  with the corrected passive tables. See `CHANGELOG_DATA.md` for details.
- The secret check shared by GitHub Pages publishing and `ibl-submit` now also finds quoted
  (JSON) credentials, more key names (such as `SECRET_KEY`, `AWS_SECRET_ACCESS_KEY`,
  `ALYX_PWD`), `--password` arguments, credentials in URLs and after `curl -u`, Basic and Token
  authorization headers, bearer tokens, AWS, Slack, Google, Stripe, Hugging Face, GitLab and npm
  tokens, JWTs and every private-key type. In a report it also checks the text as shown, where
  Quarto writes quotes as `&quot;`. Redaction removes the whole quoted value (spaces,
  apostrophes and escaped quotes included, also when the JSON is escaped several times) and the
  whole key.

### Fixed
- Require `ibllib>=4.1.1`. `ibl-neuropixel` 1.15.0 removed `ibldsp.utils.sync_timestamps`,
  which older `ibllib` still imports, so `uv sync` (which picked `ibllib` 4.0.1) gave an
  install where importing `brainwidemap` failed and the dataset tests could not run. `ibllib`
  4.1.1 requires `pandas<3`, so pandas 2.x is now used on every Python version.

---

## [0.2.0] - 2026-06-08

### Added
- `bwm_ephys` dataset version 1.2.0 with waveforms, additional waveform features for each cluster and autocorrelograms.
See `CHANGELOG_DATA.md` for further details.

### Changed
- `scripts/download_datasets.py`: `bwm_ephys` archive updated to version 1.2.0
  (new filename, SHA1, and URL).
- Skill references updated to document the new cell-level files and loading
  guidance for `bwm_ephys ≥ 1.2.0`.

---

## [0.1.0] - 2026-02 *(initial release)*

### Added
- Initial agent scaffold with `bwm_ephys 1.1.0` and `bwm_behavior 1.1.0` datasets.
- Skill system for IBL data loading, analysis, anatomy, and Neuropixels access.
- `scripts/download_datasets.py` for bootstrapping public BWM archives.

---

[Unreleased]: https://github.com/int-brain-lab/ibl-ai-agent/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/int-brain-lab/ibl-ai-agent/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/int-brain-lab/ibl-ai-agent/releases/tag/v0.1.0
