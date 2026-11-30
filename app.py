import streamlit as st
import pandas as pd, json, time, io, re, os
from polymorph.core import FORMATS, ollama_generate, ollama_generate_stream, ollama_verify, groq_generate, groq_generate_stream, groq_verify, deterministic_checks, extractive_summary, word_count

def get_groq_api_key():
 try:
  secret_key=st.secrets.get("GROQ_API_KEY","")
 except Exception:
  secret_key=""
 return secret_key or os.getenv("GROQ_API_KEY","")

st.set_page_config(page_title="PolyMorph",page_icon="P",layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
:root{--gold:#c9a45c;--bg:#0b0b0d;--panel:#151518;--line:#29292d;--white:#f6f4ef}
.stApp{background:linear-gradient(160deg,#09090b,#111113 60%,#0b0b0d);color:var(--white);font-family:'DM Sans',sans-serif}
.block-container{max-width:1440px;padding-top:2rem;padding-bottom:3rem}
h1,h2,h3{font-family:'Playfair Display',serif!important;color:#f8f6f1!important}
p,li,label,div{font-family:'DM Sans',sans-serif}
[data-testid="stSidebar"]{background:#101012;border-right:1px solid #28282c}
.stButton>button,.stDownloadButton>button{border:1px solid #c9a45c;background:linear-gradient(135deg,#c9a45c,#a77c37);color:#111;font-weight:700;border-radius:10px;transition:all .18s ease;min-height:2.7rem}
.stButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-2px);box-shadow:0 8px 24px #c9a45c40;background:#e0bd78;color:#111}
.stTextArea textarea,.stTextInput input,.stSelectbox div[data-baseweb="select"]{background:#161619!important;border:1px solid #333338!important;border-radius:10px!important;color:#f8f6f1!important}
[data-testid="stMetric"]{background:#161619;border:1px solid #333;border-radius:12px;padding:1rem}
.stTabs [data-baseweb="tab"]{color:#aaa;border-radius:8px;padding:12px 16px}
.stTabs [aria-selected="true"]{color:#d8b66f!important;border-bottom-color:#c9a45c!important}
hr{border-color:#303034}
div[data-testid="stExpander"]{border:1px solid #303034;border-radius:12px;background:#141416}
div[data-testid="stProgress"] div{background:#c9a45c}
.hero{border:1px solid #343035;background:radial-gradient(ellipse at top right,#2a2115,#121214 60%);border-radius:20px;padding:28px;margin-bottom:24px}
.eyebrow{letter-spacing:3px;color:#c9a45c;font-size:12px;font-weight:700}
.hero-title{font-family:'Playfair Display',serif;font-size:42px;color:#f7f4ee;line-height:1.1}
.hero-sub{color:#a9a6a1;margin-top:10px;font-size:15px}
.output-card{background:#151518;border:1px solid #323238;border-radius:16px;padding:18px}
</style>""",unsafe_allow_html=True)
st.markdown('<div class="hero"><div class="eyebrow">DOCUMENT INTELLIGENCE • LOCAL + CLOUD AI</div><div class="hero-title">PolyMorph</div><div class="hero-sub">Transform once. Communicate in every format. Grounded in your source.</div></div>',unsafe_allow_html=True)
with st.sidebar:
 st.markdown("### POLYMORPH")
 st.caption("Local + cloud transformation studio")
 provider=st.radio("AI provider",["Ollama (local)","Groq Cloud"],index=0)
 groq_api_key=get_groq_api_key()
 if provider=="Ollama (local)":
  model=st.selectbox("Ollama model",["llama3.2:1b","llama3.2:3b","llama3.1:8b"],index=0)
  st.caption("Make sure this model is installed and Ollama is running on your computer.")
  generate_fn=ollama_generate
  generate_stream_fn=ollama_generate_stream
  verify_fn=ollama_verify
  provider_ready=True
 else:
  model=st.selectbox("Groq model",["openai/gpt-oss-120b","openai/gpt-oss-20b"],index=0)
  st.caption("Cloud inference uses your Groq API key and its free-tier limits.")
  st.info("When Groq Cloud is selected, source documents and generated text are sent to Groq for processing. Do not submit confidential or sensitive documents.")
  generate_fn=lambda source,fmt,selected_model:groq_generate(source,fmt,selected_model,groq_api_key)
  generate_stream_fn=lambda source,fmt,selected_model:groq_generate_stream(source,fmt,selected_model,groq_api_key)
  verify_fn=lambda source,output,selected_model:groq_verify(source,output,selected_model,groq_api_key)
  provider_ready=bool(groq_api_key)
  if not provider_ready:
   st.warning("Add GROQ_API_KEY in Streamlit Secrets to enable Groq Cloud.")
 st.markdown("---")
 st.caption("Source → generation → constraint checks → export")
 st.caption("Local Ollama and Groq Cloud are both supported.")

pages=st.tabs(["✦ Studio","CSV Batch","Evaluation","Project"])
with pages[0]:
 left,right=st.columns([1.08,.92],gap="large")
 with left:
  st.markdown("### Source workspace")
  source=st.text_area("Paste source document",height=270,placeholder="Paste a report, announcement, memo, article or policy document…")
  upload=st.file_uploader("Or upload text / Markdown",type=["txt","md"],key="txtupload")
  if upload:
   source=upload.read().decode("utf-8",errors="replace")
   st.caption(f"Loaded {upload.name} · {word_count(source)} words")
  formats=st.multiselect("Output formats",list(FORMATS.keys()),default=list(FORMATS.keys()))
  verify=st.checkbox("Run AI-assisted source consistency review (slower)",False)
  generate=st.button("✦ Transform document",type="primary",use_container_width=True,disabled=not source.strip() or not formats or not provider_ready)
 with right:
  st.markdown("### Output specifications")
  for fmt in formats:
   with st.expander(fmt):
    s=FORMATS[fmt];st.write("**Length** ·",s["words"]);st.write("**Structure** ·",s["structure"]);st.write("**Tone** ·",s["tone"])
  st.markdown("### Extractive baseline")
  if source.strip():st.markdown("**TF-IDF reference**");st.text(extractive_summary(source,140))
 if generate:
  all_results=[];start=time.time();prog=st.progress(0);status=st.empty()
  try:
   for i,fmt in enumerate(formats):
    status.markdown(f"**Generating {fmt}** · {i+1}/{len(formats)}")
    placeholder=st.empty();chunks=[]
    for chunk in generate_stream_fn(source,fmt,model):
     chunks.append(chunk);placeholder.markdown("".join(chunks))
    output="".join(chunks).strip()
    checks=deterministic_checks(output,fmt)
    factual=verify_fn(source,output,model) if verify else None
    all_results.append({"format":fmt,"output":output,"checks":checks,"factual":factual,"source":source,"seconds":round(time.time()-start,1)})
    prog.progress((i+1)/len(formats))
   st.session_state["results"]=all_results
   st.session_state["last_source"]=source
   status.success(f"All outputs generated · {time.time()-start:.1f} sec")
  except Exception as e:
   status.error("Generation failed. Check your selected provider, API key, model availability, and provider usage limits.")
   st.exception(e)
 if st.session_state.get("results"):
  results=st.session_state.results
  st.markdown("---")
  st.markdown("### Your transformations")
  outtabs=st.tabs([r["format"] for r in results])
  for tab,r in zip(outtabs,results):
   with tab:
    st.markdown('<div class="output-card">',unsafe_allow_html=True)
    st.markdown(r["output"])
    st.markdown('</div>',unsafe_allow_html=True)
    c1,c2=st.columns([1,3])
    with c1:st.metric("Words",word_count(r["output"]))
    with c2:st.metric("Generation time",f'{r.get("seconds",0)} s')
    st.button("Copy output",key="copy_"+r["format"],on_click=lambda text=r["output"]:st.session_state.update({"copy_payload":text}))
    if st.session_state.get("copy_payload"):st.code(st.session_state.copy_payload)
    st.markdown("**Constraint validation**")
    for check in r["checks"]:st.write(("✓" if check["passed"] else "⚠"),check["name"],"—",check["detail"])
    if r.get("factual"):
     f=r["factual"];st.markdown("**Model-assisted factual review**");st.write("Unsupported",f.get("unsupported_claims",[]));st.write("Contradicted",f.get("contradicted_claims",[]));st.caption(f.get("explanation",""))
    st.download_button("Download TXT",r["output"],r["format"].lower().replace(" ","_")+".txt",key="txt_"+r["format"])
  st.markdown("### Export all")
  all_text="\n\n"+"\n\n".join("# "+r["format"]+"\n\n"+r["output"] for r in results)
  st.download_button("Download combined TXT",all_text,"polymorph_transformed.txt")
  df=pd.DataFrame([{"format":r["format"],"source":r["source"],"output":r["output"],"checks":json.dumps(r["checks"]),"factual":json.dumps(r["factual"])} for r in results])
  st.download_button("Export CSV",df.to_csv(index=False),"polymorph_results.csv","text/csv")
  try:
   from docx import Document
   from docx.shared import Pt, Inches
   doc=Document();sec=doc.sections[0];sec.top_margin=Inches(.75);sec.bottom_margin=Inches(.75)
   doc.styles["Normal"].font.name="Aptos";doc.styles["Normal"].font.size=Pt(10.5)
   doc.add_heading("PolyMorph | Transformed Documents",0)
   for r in results:
    doc.add_heading(r["format"],level=1)
    for para in r["output"].splitlines():
     p=para.strip()
     if not p:continue
     if p.startswith("#"):doc.add_heading(p.lstrip("# ").strip(),level=min(p.count("#"),3))
     elif p.startswith("- ") or p.startswith("* "):doc.add_paragraph(p[2:],style="List Bullet")
     else:doc.add_paragraph(p)
    doc.add_page_break()
   buf=io.BytesIO();doc.save(buf);buf.seek(0)
   st.download_button("Download formatted DOCX",buf.getvalue(),"polymorph_output.docx",mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
  except Exception as e:st.info("DOCX export unavailable: install python-docx. "+str(e))
  try:
   from reportlab.lib.pagesizes import letter
   from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
   from reportlab.lib import colors
   from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak
   from reportlab.lib.units import inch
   pdfbuf=io.BytesIO();pdf=SimpleDocTemplate(pdfbuf,pagesize=letter,rightMargin=54,leftMargin=54,topMargin=54,bottomMargin=54)
   styles=getSampleStyleSheet();story=[Paragraph("PolyMorph | Transformed Documents",styles["Title"]),Spacer(1,16)]
   for r in results:
    story.append(Paragraph(r["format"],styles["Heading1"]))
    for para in r["output"].splitlines():
     p=para.strip()
     if not p:continue
     safe=p.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
     if p.startswith("#"):story.append(Paragraph(safe.lstrip("# ").strip(),styles["Heading2"]))
     elif p.startswith("- ") or p.startswith("* "):story.append(Paragraph("• "+safe[2:],styles["BodyText"]))
     else:story.append(Paragraph(safe,styles["BodyText"]))
    story.append(PageBreak())
   pdf.build(story);pdfbuf.seek(0)
   st.download_button("Download formatted PDF",pdfbuf.getvalue(),"polymorph_output.pdf",mime="application/pdf")
  except Exception as e:st.info("PDF export unavailable: install reportlab. "+str(e))
with pages[1]:
 st.markdown("### CSV transformation")
 st.caption("CSV must contain a source text column; optional ID column is supported. Each row is processed and exported with results and checks.")
 csvfile=st.file_uploader("Upload source CSV",type=["csv"],key="batchcsv")
 if csvfile:
  try:
   df=pd.read_csv(csvfile);st.dataframe(df.head(10),use_container_width=True)
   textcol=st.selectbox("Source text column",df.columns.tolist(),index=(df.columns.tolist().index("text") if "text" in df.columns else 0))
   idcol=st.selectbox("Document ID column (optional)",["(row number)"]+df.columns.tolist())
   batchformats=st.multiselect("Batch formats",list(FORMATS),default=["Executive Summary","Briefing Note"])
   limit=st.number_input("Maximum rows to process",min_value=1,max_value=min(200,int(len(df))),value=min(10,len(df)))
   if st.button("Run CSV batch",disabled=not batchformats):
    rows=[];progress=st.progress(0);status=st.empty()
    for ix,row in df.head(int(limit)).iterrows():
     docid=str(row[idcol]) if idcol!="(row number)" else str(ix+1)
     textsrc=str(row[textcol])
     for fmt in batchformats:
      status.write(f"{docid}: {fmt}")
      out=generate_fn(textsrc,fmt,model);checks=deterministic_checks(out,fmt)
      rows.append({"id":docid,"format":fmt,"source":textsrc,"output":out,"word_count":word_count(out),"checks":json.dumps(checks),"pass":all(c["passed"] for c in checks)})
     progress.progress((ix+1)/min(int(limit),len(df)))
    res=pd.DataFrame(rows);st.dataframe(res,use_container_width=True)
    st.download_button("Download transformed CSV",res.to_csv(index=False),"polymorph_batch.csv","text/csv")
  except Exception as e:st.error("Could not read/process CSV: "+str(e))
with pages[2]:
 st.markdown("### Evaluation dashboard")
 evalfile=st.file_uploader("Load results CSV",type=["csv"],key="evaluation")
 if evalfile:
  d=pd.read_csv(evalfile);st.dataframe(d,use_container_width=True)
  if "pass" in d:st.metric("Output pass rate",f'{100*d["pass"].astype(bool).mean():.1f}%')
 st.markdown("#### Rating rubric (1–5)")
 st.write("Rate clarity, factual accuracy, relevance and usefulness. Human scores should come from real reviewers.")
with pages[3]:
 st.markdown("### Project overview")
 st.write("Multi-format document transformation under explicit length, tone and structure constraints. Local inference, deterministic validation, TF-IDF baseline, batch CSV processing and export.")
 st.warning("Automatic checks and model-assisted factual review are indicators, not ground truth. Evaluate outputs against the source and report human ratings honestly.")
