# PolyMorph 🧬

**Multi-Format Content Transformation Pipeline** — a free, local-first AI Foundations coursework prototype with an optional hosted inference mode.

Transform one source document into four formats:
- Executive Summary
- Briefing Note
- Slide Outline
- Email Draft

It applies explicit length/structure rules, runs deterministic checks, optionally asks an AI model to check factual support, and includes an extractive TF-IDF summarization baseline and batch experiment tooling.

## Technology stack
- Python + Streamlit
- Ollama for local model inference
- Groq Cloud API as an optional hosted inference provider
- TF-IDF sentence ranking with scikit-learn
- pandas for experiment output

The application can run locally with Ollama without a paid API key. The hosted version can use Groq's free API tier, subject to account/model rate limits. No paid billing is required for the intended coursework deployment.

## 1. Local setup with Ollama

Install Ollama from https://ollama.com/download and open it. In a terminal:

```bash
ollama pull llama3.2:3b
```

## 2. Run PolyMorph locally

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The browser opens to the local app (typically http://localhost:8501). Select **Ollama (local)** in the sidebar.

## 3. Optional Groq Cloud mode

1. Create an account at https://console.groq.com/ and generate an API key.
2. In the project root, create `.streamlit/secrets.toml` (this file is ignored by Git).
3. Add:

```toml
GROQ_API_KEY = "paste-your-key-here"
```

4. Restart Streamlit and select **Groq Cloud** in the sidebar.
5. Choose `openai/gpt-oss-120b` or `openai/gpt-oss-20b`.

For Streamlit Community Cloud, paste the same TOML setting into the app's **Settings → Secrets**. Never commit an API key or paste it into source code.

**Privacy:** when Groq Cloud is selected, the source document and prompts are sent to Groq's API for processing. Do not submit confidential, personal, or otherwise sensitive documents unless you have permission and have reviewed the provider's data-handling terms.

Free API access has rate limits and may change. A rate-limit response means the free quota or a model limit has been reached; retry after the provider's reset window or select another available model. No paid fallback is configured.

## 4. Use the app

1. Paste or upload a text document.
2. Select the AI provider in the sidebar.
3. Select the output formats.
4. Generate the outputs.
5. Review constraint checks.
6. Optionally run model-assisted factual verification (additional inference).
7. Download each output or export CSV.

## 5. Batch experiment for 200 documents

Prepare a CSV with columns `id,text`. Use a permitted dataset and keep source/licensing notes. Avoid committing large dataset files or content you are not licensed to redistribute.

```bash
python scripts/run_batch.py --input data/documents.csv --output results --model llama3.2:3b --limit 200
```

For optional verifier calls:

```bash
python scripts/run_batch.py --input data/documents.csv --output results --model llama3.2:3b --limit 200 --verify
```

The batch script writes:
- `results/outputs.csv` — generated outputs and deterministic checks
- `results/baseline_summaries.csv` — TF-IDF extractive summaries
- `results/metrics.json` — constraint-check aggregates
- `results/human_rating_template_50.csv` — rating template for 50 documents × 4 formats
- `results/outputs/` — per-document outputs

## Dataset

A tiny synthetic smoke-test dataset can be created:

```bash
python scripts/make_sample_dataset.py
```

This sample is for testing only, not sufficient for the required 200-document experiment. Acquire a permitted dataset, check its terms, and create a CSV with `id,text` columns. Do not redistribute copyrighted dataset content without permission.

## Metrics and limitations

- Constraint check pass rate is the percentage of individual automated checks that passed. The batch script also reports output-level pass rate.
- The factuality verifier is an LLM-based aid, not ground truth; review outputs manually.
- The human rating template has blank cells. Fill these with real ratings; do not report fabricated results.
- Baseline comparison is intended to compare executive-summary outputs against TF-IDF extractive summaries on the same source sample.
- The slide-outline validation is deliberately simple and should be checked manually.

## Free deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for the Streamlit Community Cloud setup. The cloud UI uses Groq; local Ollama remains available when running the project on your own computer.

## Project structure

```
PolyMorph/
├── app.py
├── polymorph/core.py
├── scripts/run_batch.py
├── scripts/make_sample_dataset.py
├── data/
├── tests/
├── requirements.txt
└── README.md
```
