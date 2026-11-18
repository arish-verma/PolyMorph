import streamlit as st
import pandas as pd, json, re, time
from pathlib import Path
from polymorph.core import FORMATS, ollama_generate, ollama_verify, deterministic_checks, extractive_summary, word_count, constraint_rate

st.set_page_config(page_title="PolyMorph | AI Content Transformation", page_icon="🧬", layout="wide")
st.markdown("<style>.block-container{max-width:1200px;padding-top:1.6rem}.stTabs [data-baseweb='tab']{font-weight:600}</style>",unsafe_allow_html=True)
st.title("🧬 PolyMorph")
st.caption("Multi-format content transformation • local-first • open-source • coursework prototype")
with st.sidebar:
    st.header("⚙️ Settings")
    model=st.text_input("Ollama model", value="llama3.2:3b", help="Model must be installed in Ollama locally. Smaller models are easier to run.")
    st.markdown("**Suggested free model:** `llama3.2:3b` (download once using Ollama).")
    st.markdown("---")
    st.markdown("**Pipeline:** Generate → validate constraints → verify factual claims → export/evaluate.")
    st.caption("Nothing is sent to a paid API. In local mode, text is processed by Ollama running on your machine.")

pages=st.tabs(["✨ Transform","📊 Evaluation","📚 Dataset batch","ℹ️ About"])
with pages[0]:
    col1,col2=st.columns([1,1])
    with col1:
        source=st.text_area("Source document", height=330, placeholder="Paste a source document here…")
        up=st.file_uploader("Or upload .txt / .md file",type=["txt","md"])
        if up:
            try: source=up.read().decode("utf-8")
            except Exception: st.error("Unable to decode file as UTF-8 text.")
        formats=st.multiselect("Choose formats",list(FORMATS.keys()),default=list(FORMATS.keys()))
        verify=st.checkbox("Run factual-consistency verification (additional local model inference)",value=False)
        go=st.button("Generate transformations",type="primary",disabled=not source.strip() or not formats)
    with col2:
        st.markdown("### Format rules")
        for fmt in formats:
            with st.expander(fmt,expanded=False):
                spec=FORMATS[fmt]
                st.write("**Length:**",spec['words']); st.write("**Structure:**",spec['structure']); st.write("**Tone:**",spec['tone'])
        st.markdown("### Extractive baseline")
        baseline_len=st.slider("Baseline target words",60,250,120,10)
        if source.strip():
            st.text_area("TF-IDF baseline summary",extractive_summary(source,baseline_len),height=140)
    if go:
        try:
            results=[]
            progress=st.progress(0)
            status=st.empty()
            for i,fmt in enumerate(formats):
                status.write(f"Generating **{fmt}**…")
                output=ollama_generate(source,fmt,model)
                checks=deterministic_checks(output,fmt)
                factual=None
                if verify:
                    status.write(f"Checking factual claims in **{fmt}**…")
                    factual=ollama_verify(source,output,model)
                results.append({"format":fmt,"output":output,"checks":checks,"factual":factual,"source":source,"timestamp":time.strftime("%Y-%m-%d %H:%M:%S")})
                progress.progress((i+1)/len(formats))
            st.session_state["results"]=results
            st.session_state["last_source"]=source
            status.success("Transformation complete.")
        except Exception as e:
            st.error(f"Generation failed. Is Ollama running and the selected model downloaded? Details: {e}")
    if st.session_state.get("results"):
        results=st.session_state["results"]
        st.markdown("---")
        st.subheader("Generated outputs")
        tabs=st.tabs([r['format'] for r in results])
        for tab,r in zip(tabs,results):
            with tab:
                st.markdown(r['output'])
                st.caption(f"{word_count(r['output'])} words")
                st.markdown("#### Constraint checks")
                for c in r['checks']:
                    st.write(("✅" if c['passed'] else "⚠️"),c['name'],"—",c['detail'])
                if r.get('factual') is not None:
                    f=r['factual']; st.markdown("#### Factual verification (model-assisted; not ground truth)")
                    st.write("**Supported claims**",f.get('supported_claims',[]))
                    st.write("**Unsupported claims**",f.get('unsupported_claims',[]))
                    st.write("**Contradicted claims**",f.get('contradicted_claims',[]))
                    st.caption(f.get('explanation',''))
                st.download_button(f"Download {r['format']} (.txt)",r['output'],file_name=r['format'].lower().replace(' ','_')+'.txt',key="dl"+r['format'])
        st.markdown("### Summary of automatic checks")
        allchecks=[c for r in results for c in r['checks']]
        passed=sum(c['passed'] for c in allchecks); total=len(allchecks)
        st.metric("Constraint checks passed",f"{passed}/{total}",f"{(100*passed/total if total else 0):.1f}%")
        export=[{"source_id":"interactive","format":r['format'],"source":r['source'],"output":r['output'],"checks_json":json.dumps(r['checks']),"factual_json":json.dumps(r['factual']) if r['factual'] is not None else "","rating_clarity":"","rating_accuracy":"","rating_usefulness":"","rating_notes":""} for r in results]
        st.download_button("Export outputs and evaluation template (CSV)",pd.DataFrame(export).to_csv(index=False),"polymorph_outputs.csv","text/csv")

with pages[1]:
    st.header("Evaluation dashboard")
    st.info("Use this page with your batch experiment results. Human ratings are intentionally blank until real reviewers complete them.")
    file=st.file_uploader("Upload your results CSV",type=["csv"],key="evalcsv")
    if file:
        df=pd.read_csv(file)
        st.dataframe(df, use_container_width=True)
        if "checks_json" in df:
            st.write("Dataset loaded. For aggregate constraint metrics, use the batch script's evaluation JSON or export a rated sample.")
        numeric=[c for c in df.columns if c.startswith("rating_")]
        if numeric:
            for c in numeric:
                df[c]=pd.to_numeric(df[c],errors="coerce")
            st.dataframe(df[numeric].mean().to_frame("Mean rating"))
        st.download_button("Download loaded dataset",df.to_csv(index=False),"evaluation_copy.csv")
    st.markdown("### Rating guide (1–5)")
    st.markdown("1 = very poor • 2 = poor • 3 = acceptable • 4 = good • 5 = excellent. Rate clarity, factual accuracy, relevance and usefulness; keep the rubric consistent.")

with pages[2]:
    st.header("Batch experiment: 200 documents")
    st.markdown("Batch processing is handled by `scripts/run_batch.py`. It accepts a CSV with `id` and `text` columns and generates four formats for each source, plus the TF-IDF baseline.")
    st.code("python scripts/run_batch.py --input data/documents.csv --output results --model llama3.2:3b --limit 200",language="bash")
    st.markdown("**CSV schema:** `id,text` (one source document per row). A rated sample CSV is also created for the first 50 document IDs.")
    st.markdown("Dataset loading is deliberately separate so you can verify dataset licences and avoid committing copyrighted data into GitHub.")

with pages[3]:
    st.header("About PolyMorph")
    st.markdown("**Course project:** Multi-Format Content Transformation Pipeline. Convert a source document into an executive summary, briefing note, slide outline and email draft under explicit length, tone and structure rules. Evaluate measurable constraint adherence and use model-assisted claim checking to flag potential factual errors.")
    st.warning("Factual-consistency verification is model-assisted and can miss errors or flag supported claims. Report this as an estimated metric, and manually review your 50-document sample.")
    st.markdown("**Free/local stack:** Python • Streamlit • Ollama • TF-IDF / scikit-learn • pandas. No paid API is required.")
