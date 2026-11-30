# Free deployment guide

This project supports a free hosted UI with Groq cloud inference, while retaining local Ollama for development and offline/local demos.

## Architecture

- **Application hosting:** Streamlit Community Cloud (free).
- **Source code:** GitHub repository `arish-verma/PolyMorph`.
- **Hosted inference:** Groq API using a model available to the account's free tier.
- **Local inference:** Ollama at `http://localhost:11434` remains unchanged.

Streamlit Community Cloud cannot access Ollama running on your personal computer. Select **Groq Cloud** in the deployed app. Select **Ollama (local)** when running the application on a computer with Ollama installed.

## A. Create a Groq API key

1. Sign up at https://console.groq.com/.
2. Open https://console.groq.com/keys and create an API key.
3. Copy the key privately. Do not commit it to GitHub or share it in screenshots.
4. The app currently offers `openai/gpt-oss-120b` and `openai/gpt-oss-20b`. Confirm that the selected model is enabled for your Groq account and free-tier limits.

Groq free-tier access is rate-limited. Limits vary by model and account and can change. This project does not configure paid billing or a paid fallback.

## B. Authorize Streamlit Community Cloud

1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Connect the GitHub account that owns `arish-verma/PolyMorph`.
3. Because the repository is private, grant Streamlit the additional private-repository access requested in its Linked accounts settings.
4. Streamlit requires admin permission on the repository to deploy it.

Official instructions: https://docs.streamlit.io/deploy/streamlit-community-cloud

## C. Deploy the app

1. In Streamlit Community Cloud, select **Create app**.
2. Choose **Yup, I have an app**.
3. Repository: `arish-verma/PolyMorph`.
4. Branch: `main` (or the reviewed deployment branch after it is merged).
5. Main file path: `app.py`.
6. Open **Advanced settings → Secrets** and paste:

```toml
GROQ_API_KEY = "your-groq-api-key"
```

7. Save and deploy. Choose an available `streamlit.app` subdomain.

Keep the API key in Streamlit Secrets only. Never place it in `app.py`, `core.py`, README files, or Git commits.

## D. Test the deployed app

1. Open the public Streamlit URL.
2. In the sidebar, choose **Groq Cloud**.
3. Select `openai/gpt-oss-120b` (or the other available model).
4. Paste a short, non-sensitive sample document.
5. Generate one format first, then test all four formats and the optional factuality review.
6. Test TXT, CSV, DOCX, and PDF downloads.
7. If the app reports a missing key, re-check Streamlit Secrets and reboot the app.
8. If Groq returns a rate-limit or model-access error, check the Groq Console limits and model access.

## E. Local mode remains available

For local development, install Ollama and a model:

```bash
ollama pull llama3.2:3b
python -m pip install -r requirements.txt
streamlit run app.py
```

Choose **Ollama (local)** in the sidebar. The optional local Groq key can be stored in `.streamlit/secrets.toml`, which is excluded by `.gitignore`.

## Privacy and cost notes

- Groq Cloud mode sends the source text and prompt to Groq for processing. Do not upload confidential, personal, or sensitive documents without appropriate permission and review of the provider's data-handling terms.
- Ollama mode sends inference requests to the local Ollama service on the user's computer.
- Streamlit Community Cloud and Groq free access are subject to their current fair-use, quota, and service policies. "Free" does not mean unlimited capacity or guaranteed uptime.
- No custom domain, paid server, or paid API fallback is required for this coursework deployment.
