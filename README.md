# PolyMorph 🧬

**Multi-Format Content Transformation Pipeline** — a free, local-first AI Foundations coursework prototype.

Transform one source document into four formats:
- Executive Summary
- Briefing Note
- Slide Outline
- Email Draft

It applies explicit length/structure rules, runs deterministic checks, optionally asks a local model to check factual support, and includes an extractive TF-IDF summarization baseline and batch experiment tooling.

## Free/local stack
- Python + Streamlit
- [Ollama](https://ollama.com/) to run a local model
- TF-IDF sentence ranking with scikit-learn
- pandas for experiment output

No paid API key is required. Local inference uses your own computer's resources.

## 1. Install Ollama and model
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

The browser opens to the local app (typically http://localhost:8501).

## 3. Use the app
1. Paste or upload a text document.
2. Select the output formats.
3. Generate the outputs.
4. Review constraint checks.
5. Optionally run model-assisted factual verification (additional inference).
6. Download each output or export CSV.

## 4. Batch experiment for 200 documents
Prepare a CSV with columns `id,text`. Use a permitted dataset and keep source/licensing notes. Avoid committing datasets you are not licensed to redistribute.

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
Streamlit Community Cloud can host the UI, but it cannot access your PC's local Ollama server. A hosted version needs a compatible hosted inference endpoint or cloud model. Free quotas and policies can change. See `DEPLOYMENT.md`.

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
