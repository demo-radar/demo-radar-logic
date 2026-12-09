# DemoLogic

**Figuring out what Berlin’s demos have to say, one slogan at a time.**

DemoLogic is the research project and AI service behind [Demo Radar](https://demo-radar.com),
a live map of Berlin demonstrations. It interprets demonstration titles, suggests
topic tags for staff review, and prepares German daily briefings. Demo Radar
translates briefings with DeepL and handles review and publication in both languages.

The project compares simple rules, TF-IDF classifiers, natural-language inference
and hosted language models before choosing a service workflow. Suggestions remain
subject to reviewer approval. Tags describe topics; they do not verify a slogan’s
claims or judge its position.

## How it fits together

```mermaid
flowchart LR
    Feed[Public Berlin demonstration records] --> Radar[Demo Radar backend]
    Radar --> Logic[DemoLogic: suggest tags or draft a briefing]
    Logic --> Model[Configured model provider]
    Model --> Logic
    Logic --> Review[Demo Radar: tag review and briefing publication]
    Review --> Public[Approved tags and published briefings on the public map]
```

DemoLogic validates requests and saves answers, usage and recovery state. Demo
Radar owns event data, background jobs, staff permissions and publication.
Staging and production default to OpenAI Sol 6.2 for new tagging and
daily-summary runs. The [provider guide](docs/provider-settings.md) lists the
reviewed profiles and explains their configuration.

### Deployed provider settings

As of 9 December 2026 (Berlin time), Hetzner is disabled in staging and
production because inference on the deployed account is now paid. Its profiles,
credentials and saved results are retained; disabling calls does not retire the
provider or delete earlier work.

This is an operator configuration change, not a source-code release:

- DemoLogic sets `DEMOLOGIC_FREE_TIER_CONFIRMED=false` to block new Hetzner
  calls, including explicitly selected Hetzner profiles.
- `DEMOLOGIC_OPENAI_ENABLED=true`,
  `DEMOLOGIC_CONFIG_ID=openai-sol-6-2-v4-v1` and
  `DEMOLOGIC_SUMMARY_CONFIG_ID=openai-sol-6-2-daily-v1` select Sol 6.2.
  OpenAI credentials and spending settings remain in private configuration.
- Radar sets `DEMOLOGIC_TAGS_FREE_TIER_CONFIRMED=false` and
  `DEMOLOGIC_PROVIDER_SETTINGS_ENABLED=true`. Its audited provider defaults
  select those same two Sol 6.2 profiles for new runs. Existing jobs retain
  their saved contracts; changing defaults does not retarget them.

Radar displays a spending warning starting at **$2**. DemoLogic enforces a
**$10 hard cap per UTC day**. Staging and production have separate ledgers, so this is not a combined
$10 allowance across both environments.

For a settings change, drain AI admission, back up private configuration and
saved state, then recreate DemoLogic and Radar's worker and active API using
the existing images. Verify provider availability, defaults, spending controls
and saved-result preservation before restoring admission. A container restart
alone does not reload changed Compose environment values.

Re-enabling Hetzner requires reviewing its current pricing and adding approved
paid-call accounting and limits first. Do not restore the old free-account
confirmation for a paid account. See [environment settings](docs/environment.md)
and [task execution](docs/task-execution.md) for configuration and recovery.

## How it helps Demo Radar

DemoLogic gives me a starting point when reviewing demonstrations for
[Demo Radar](https://demo-radar.com): suggested topic tags and a draft daily
briefing. I can keep the tags, change them or reject them before anything is
published. Saved answers can be reused for matching events, and I can approve
tagging rules for future dates.

Demo Radar supports manual review and automatic publication for daily
briefings. Readers see the saved edition without another model call.

### Production tag review

As of 7 November 2026, **tags were kept unchanged for 648 of 854 reviewed
event records (75.9%)** in production. Tags were changed for the other 206.
This shows how often suggestions were kept. It is not a separate test of model
accuracy. We have not yet measured time saved.

[How DemoLogic helps in practice](docs/demo-radar-in-practice.md) explains the
workflow, how these numbers are counted, and how they relate to the research.

## Try it without private data or model calls

Requirements: [uv](https://docs.astral.sh/uv/) and Python 3.13; Docker for the API walkthrough.
From this checkout:

```bash
uv python install
uv sync --locked --group notebooks --group service
uv run --locked --group notebooks --group service pytest -q
docker build -t demologic:reproduction .
python3 scripts/smoke_service.py demologic:reproduction
```

The walkthrough uses invented responses and checks authentication, tagging,
daily drafts, saved-answer replay and restart recovery. It needs no provider key
or private dataset. **Demo mode is a software fixture, not a real model result.**
See the [complete reproduction guide](docs/reproducibility.md) for setup and expected output.

## What the research found

On the original **121-group final comparison**, F1 was **33.7% for regex,
39.7% for TF-IDF and 65.5% for Qwen**. No candidate met the combined targets of
80% precision, 80% recall and 95% coverage.

After rubric development, a separate **34-case fresh check** gave Qwen
87.0% precision / 73.4% recall and Gemini 87.5% / 76.6%; both had 97.1% coverage.
These are different studies, not one improvement curve. References were supplied
by **one reviewer**, and some require interpretation or extra context.
The small timing trial did not establish reliable staff time savings.

Read the [methodology and limitations](docs/methodology.md),
[original final results](docs/plan/final-evaluation.md) and
[fresh-case results](docs/results/fresh-v4-confirmation.md).
Raw datasets, reference labels, predictions and provider responses are private.
The public examples reproduce software behavior, not those private scores.

## Find your way

- [Documentation index](docs/README.md): architecture, API and research reading paths.
- [Notebook index](notebooks/README.md): each experiment’s purpose and required inputs.
- [Task execution](docs/task-execution.md) for profiles, recovery and upgrades.
- [Service API](docs/service-api.md) for endpoints and request contracts.
- [Service file tree](docs/service-api.md#code-map-and-checks): task assembly, providers and journal components.
- [Contributing](CONTRIBUTING.md): setup, checks and publication rules.
- [Security reporting](SECURITY.md): how to report a concern privately.

Code: [Apache License 2.0](LICENSE). Private data is not distributed with the code.
Third-party models and source material retain their own terms and attribution.

**Author: Roy Grossman.**
