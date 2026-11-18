<<<<<<< HEAD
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
ollama run llama3.2:3b
```

The `run` command can be exited after the model responds. Ollama should remain running in the background.

## 2. Run PolyMorph locally

**Windows PowerShell:**

```powershell
cd PolyMorph
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

**macOS/Linux:**

```bash
cd PolyMorph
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

For optional verifier calls (costs more local compute/time):

```bash
python scripts/run_batch.py --input data/documents.csv --output results --model llama3.2:3b --limit 200 --verify
```

The batch script writes:
- `results/outputs.csv` — all generated outputs and deterministic checks
- `results/baseline_summaries.csv` — TF-IDF extractive summaries
- `results/metrics.json` — constraint-check aggregates
- `results/human_rating_template_50.csv` — blank rating template, 50 documents × 4 formats
- `results/outputs/` — per-document text outputs

## Dataset
A tiny synthetic smoke-test dataset can be created:

```bash
python scripts/make_sample_dataset.py
```

This sample is for testing only. It is **not** sufficient for the required 200-document experiment. Acquire CNN/DailyMail and/or open-license documents separately, check the specific version's licensing/terms, and create a CSV with `id,text` columns. Do not redistribute copyrighted dataset content without permission.

## Metrics and limitations
- Constraint check pass rate is the percentage of individual automated checks that passed. The batch script also reports output-level pass rate (all checks passed for an output).
- The factuality verifier is an LLM-based aid. It is not a ground-truth detector and can miss or misclassify claims. Review the sample manually and clearly state your operational metric definition in the report.
- The human rating template has blank cells. Fill these with real ratings; do not report fabricated results.
- Baseline comparison is intended to compare executive-summary outputs against TF-IDF extractive summaries on the same source sample.
- Slide-outline heading and bullet validation is deliberately simple and depends on the generated heading style. Check the output format.

## Free deployment
For the first release, use local Ollama for generation. Hosted free Streamlit environments generally cannot access a model running on your PC. A free hosted version therefore requires either a compatible hosted free inference endpoint (subject to quota and availability) or a cloud-hosted model/container that fits free-tier resources. Do not put private documents into public hosted inference without consent. See `DEPLOYMENT.md` for options.

## Project structure

```text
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
=======
# PolyMorph
Multi-format-Content-Pipeline
An AI tool that takes one document and automatically turns it into multiple versions of that document for different purposes, while checking that the AI hasn't changed, fabricated, or distorted the facts.  Problem solved: people often have the same information but need to communicate it differently to different audiences.
>>>>>>> 05ffa4573ccaedab308b543dbaac4bbe4285609d
