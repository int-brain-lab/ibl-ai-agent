# IBL AI Agent

**IBL AI Agent** helps you use a coding agent such as [**OpenAI Codex**](https://openai.com/codex/) or [**Claude Code**](https://www.anthropic.com/product/claude-code) to interactively analyze [**International Brain Laboratory (IBL)**](https://www.internationalbrainlab.com/) data.

To use it: clone this repository, start your coding agent inside the main directory, and ask the agent a scientific question about IBL data. The repository gives the agent the instructions it needs to write analysis code, make plots, write a report, and publish it on the web.  It is designed for collaborative, scientist-in-the-loop operation: you work with the AI to explore data, refine hypotheses, and perform final confirmatory analysis. 

## What This Is

- A **work in progress**.
- An invitation for feedback, issues, pull requests, and collaborators.
- A repository designed for agentic coding workflows with file and shell access.
- A **scientist-in-the-loop** workflow, not a one-shot answer generator.
- A way to ask focused questions about IBL data.
- A compressed representation of the **IBL Brain Wide Map (BWM) data** that makes BWM analyses easier and quicker.

Previous testing reported by the maintainers used OpenAI Codex with GPT5-5, and Claude Code and Mistral less extensively. This is historical experience, not a compatibility guarantee for current models. Cheaper and open-weight models have not been established as compatible by this repo's tests.

Your coding agent needs to read `AGENTS.md` and referenced files, edit files, run shell commands, and pause for user feedback. Access and payment requirements depend on the agent and provider. `CLAUDE.md` points to the same repository instructions; other agents may need to be directed to `AGENTS.md` explicitly.

## What This Is Not

- It can make mistakes, and does not guarantee correct scientific answers.
- **You are responsible** for any scientific results produced. The agent does not replace your judgment. Before believing any conclusions, let alone publishing them, you still need to inspect the assumptions, plots, statistics, and code.
- It is not meant to run unattended. The best workflow is interactive: explore data and refine hypotheses with the agent before performing your confirmatory analysis.
- The main workflow uses preprocessed spikes, task, and video information. Specialized guidance also covers raw Neuropixels/SpikeGLX preprocessing; raw video preprocessing is outside the main workflow.
- The Agent is specifically designed for analysis of IBL data, not general neurodata.
- **You are responsible** for API, compute, storage, and download costs. Be careful with pay-as-you-go plans: long agent sessions, high thinking mode, repeated retries, large analyses, or accidental loops could lead to high charges.
- The IBL AI Agent maintainers are not responsible for any costs incurred while using this repository, or any results produced. 
- Like any agentic coding system, it can run commands and edit files through your coding agent. Use sandboxing and permissions carefully, as always when using agentic coding.

## Data

The agent is specialized for working on the **IBL Brain Wide Map (BWM)**, a large collaborative dataset mapping neural activity across the mouse brain during a decision-making task. The flagship paper is
[A brain-wide map of neural activity during complex behaviour](https://www.nature.com/articles/s41586-025-09235-0).

This repository uses a compressed representation of the BWM data. It contains the spike times of all high-quality neurons to 0.1 ms resolution with basic metadata such as their brain locations; and behavioral traces such as stimulus and response events, wheel movements, and video keypoint detections. The two default datasets (`bwm_ephys`, ~6 GB, including per-unit waveforms and autocorrelograms; `bwm_behavior`, ~2.9 GB) together fit in well under 10 GB, enabling large-scale analyses to be conducted quickly; the agent can use the original API for any other information required. With your authorization, the downloader stores these datasets under `reports/datasets/`, so ensure you have ~10 GB free. An existing copy elsewhere can be configured instead. A larger, opt-in compressed LFP dataset (`bwm_lfp`, ~14 GB) is also available; see [docs/bwm/README.md](docs/bwm/README.md) for exact sizes and contents.

For more info on what data is downloaded, and what requires the API, ask the Agent!

### Data-offline mode

To use configured local datasets without downloading data, set `IBL_AGENT_DATA_OFFLINE` flag to `1` prior to starting your coding agent:
```bash
IBL_AGENT_DATA_OFFLINE=1 claude # codex
```

If required data is missing locally, the agent will ask you to provide it.

## Scientific Workflow

IBL AI Agent is designed for interactive scientific work. Its design philosophy is that scientists usually start from conceptual questions, that usually need to be refined or changed before precise answers can be given. It takes the following steps:

- **Clarification:** the agent ensures it understood the question corectly, and creates an initial analysis plan together with the user
- **Data split:** the BWM data is split into an *exploratoration set*, which can be used freely and repeatedly to refine the scientific questions, metrics, and statistical tests; and a *confirmation set* which is held out for one-time testing of final hypotheses.  If brainwide coverage is requried for confirmatory analysis, consider using a subset of the BWM repeated site recordings for exploratoration.
- **Data exploration:** the agent and user repeatedly analyze the exploration set to refine the question further and define metrics quantifying the phenomena of interest. This step usually involves refining parameters such as time bin sizes, inclusion criteria, choosing mean vs. median, and comparing different hypothesis tests. Because the exploration set won't be used to determine your final results, you can explore it as much as you like with no risk of p-hacking. 
- **Analysis plan locking:** once the user is satisfied with a statistical approach, a statistical test is locked for confirmatory analysis. To avoid p-hacking this can only be done once, so be sure you have chosen all details carefully, for example by running power analyses or testing the approach on the exploratory dataset.
- **Confirmatory analysis:** the agent runs the locked analysis on held out data.
- **Report writing:** the agent writes a report of the analysis using Quarto 
- **Optional publication:** if the user desires, the report is uploaded to Github Pages. *The user is responsible for all published content, and must check carefully the report prior to upload to ensure no security-sensitive or inappropriate content is included*.

See [docs/workflow.md](docs/workflow.md) for the detailed scientific workflow,
project directory layout, and agent interaction pattern.

## Installation

The expected user path is to work from your own fork:

1. **Install a coding agent** such as Codex or Claude Code, and configure access through its supported provider.
2. **Clone** this repository to a directory on your computer. If you don't know git, ask your agent to clone https://github.com/int-brain-lab/ibl-ai-agent into a local directory.
3. **Start the coding agent from the cloned repository.**
4. **Type `install`** to have the agent help you complete installation by downloading data files and installing other required tools.
5. **Ask a scientific question about IBL data.**

### Optional MCP integration

The IBL agent provides a local Model Context Protocol (MCP) server that exposes scientific capabilities to compatible AI agents.

Currently, the server supports:
- Retrieval of IBL scientific skills.
- Retrieval of supporting reference documentation.
- Optional instrumentation of skill retrieval through OpenTelemetry.

MCP integration is optional. Users who do not enable the MCP server can continue using the existing filesystem-based skill retrieval workflow.

**Claude Code**

After completing the standard installation, run the following commands from the repository root:
```bash
uv sync

claude mcp add ibl -- uv run ibl-mcp
```

Verify that the server is connected:
```bash
claude mcp list
```

Restart Claude Code from the repository root. When the MCP tools are available, the agent is instructed to use them for skill and reference retrieval.

To disable the integration, run:
```bash
claude mcp remove ibl
```

**Optional telemetry**

Telemetry is disabled by default. To enable it, set `IBL_TELEMETRY_ENABLED=true` in the environment where the MCP server runs:

```bash
IBL_TELEMETRY_ENABLED=true claude # or codex
```
The MCP server must be configured and started by the agent with this variable in its environment.

Spans are stored as timestamped JSONL files in the repository's `.telemetry/` directory. The IBL agent does not configure remote telemetry collection.

## Publishing Reports

After the agent writes a final HTML report, it can publish the report to a
user-owned GitHub Pages repository. Publishing is always opt-in. Reports should
be published to your own repository, not the `ibl-ai-agent` repository.

The default public report repository is  `https://<github_owner>.github.io/ibl-ai-agent-reports/<project_slug>/`. 

**You are responsible** for checking that the report does not reveal identifying, sensitive, unpublished, or confidential information before making it public. To check, open the rendered HTML report in a browser, review the visible text, figures, captions, tables, links, hover text, and appendices, search for names, usernames, computer names, institutions, email addresses, local paths such as `C:\Users` or `/home`, passwords, tokens, subject identifiers, and unpublished or private data, and review the `files_to_publish` manifest printed by the publishing command.

## Sending Feedback

Start a message with `ibl-submit`, followed by your feedback or bug report, to send it to the IBL
maintainers. Type it without a leading `/`: Claude Code and Codex do not register `ibl-submit` as
a slash command and reject the slash form before the agent sees it. If you choose, it can also
include this session's chat (all of it or a range of messages) and your rendered report, with its
`report.qmd` only if you ask. The agent saves a draft and shows you everything that will be sent,
in an HTML preview when there is a chat or a report; it sends only after you confirm. Secrets are redacted on a best effort basis, so read the
draft before confirming. A submitted report stays private, stored in the server's database to
build the agent's memory, unless you agree to its publication on https://iblagent.iblcore.org.
See `skills/ibl-submit/SKILL.md`.

## Example Reports

Some example reports can be found at https://kdharris101.github.io/ibl-ai-agent-reports/.

## Impressions So Far

- The agent appears to function well, writing code that can analyze the BWM data much faster than possible before 
- This speed improvement, together with the large amount of data available, enables analyses using strict separation of data into exploration/confirmation sets. This approach should greatly help reduce false conclusions, and is still not universal in systems neuroscience.
- The agent often generates good ideas, but is not yet ready to run fully autonomously
- We have not yet found any egregious errors or deception
- The mistakes it does make have been similar to those a human scientist would (for example metrics that might be biased by firing rate or nonsense correlations).

## Future Work

This is work in progress! Current candidate directions:

- Capability to export entire chat logs.
- More "neuroscience folklore": suggested plots to make and analyses to try; mistakes to avoid; negative controls and failure modes.

## Contribute

Feedback, issues, pull requests, and collaborators are welcome.

- When you finish an analysis, ask the Agent whether there are any generic lessons it has learned, that could be applied to answering different questions in the future. If it has a good one, ask the Agent to write a paragraph for its instruction files, and put it in a github issue. 
- Open a github issue for any other suggested features, bugs, confusing docs, missing examples, or questionable scientific behavior.
- Open a pull request for changes to documentation, skills, data-loading improvements, tests, or examples.

## FAQs

**Is the Agent designed to run unattended?**

No. The workflow is designed for interactive review of plans, code, plots,
statistics, and caveats.

**Where do outputs go?**

Scientific outputs go under the configured project root, defaulting to
`projects/<project_slug>/`. Rendered reports and their web assets go in its
dedicated `report/` directory. See
[docs/workflow.md](docs/workflow.md).

**Does it download data?**

It offers to download the main compressed BWM data to `reports/datasets/`, or can use an existing configured copy. Downloads require authorization; an already approved download does not need another approval. It may also offer additional data via the API.

**How much disk space do the public BWM derived datasets need?**

Less than 10 GB for all spikes from good units and behavior data from the BWM.
A compressed LFP dataset (`bwm_lfp`, ~14 GB) is also available but opt-in —
it is not downloaded by default; fetch it with
`scripts/download_datasets.py --lfp`.

See [docs/bwm/README.md](docs/bwm/README.md) for more details. You
will also need working space for generated artifacts.

**Can it use any IBL data?**

The repository tells the agent how to access any open IBL data via the API, but local BWM datasets are the default. 

**How do I know whether a result is trustworthy?**

Don't take the Agent's work for it! Inspect the question definition, data split, metric diagnostics, code, exploratory plots, confirmatory statistics, caveats, and report. Treat generated results as scientific claims requiring review, not as final authority.

## Related work
[Spikelab](https://www.biorxiv.org/content/10.64898/2026.04.25.720833v1.full) is an agentic system that can run on IBL data.
[Zhang and Branson](https://arxiv.org/abs/2605.12808) provide a set of benchmarks for AI neurophysiology, including some on IBL data.

## Credits

IBL AI Agent was developed by Cyrille Rossant, Gaelle Chapuis, Liam Paninski, Georg Raiser, Olivier Winter and Kenneth Harris, building on data, tools, and scientific work from the International Brain Laboratory community.

We thank our funders the Wellcome Trust (338992/Z/25/Z) and Simons Foundation (SFI-AN-NC-IBL-00010540-05) for their generous support.
