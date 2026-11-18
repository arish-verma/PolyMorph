# Free deployment guide (prototype)

## Option A: Streamlit Community Cloud (free app hosting)

Streamlit Community Cloud is the simplest hosting option for a coursework UI. It can host the Streamlit front end, but the local Ollama server in this project is **not** available in the cloud environment by default. To make generation work on a hosted app, adapt the generation functions to a free inference provider with a currently available quota, or deploy a small open model in a cloud runtime that fits its free-tier limits. Free quotas and policies can change.

1. Push the project to GitHub (do not include large dataset files or secrets).
2. Sign in to Streamlit Community Cloud and connect GitHub.
3. Select the repository, branch, and `app.py`.
4. Deploy and test the app.
5. Until you configure cloud inference, the hosted UI may not be able to generate because it expects Ollama at localhost.

## Option B: Local demo / tunnel

For a live demo from your own PC, run the app locally and use an approved temporary tunnel service only after reviewing its privacy/security implications. This is not a permanent production deployment.

## Cloud inference integration

Use a separate configuration variable for endpoint/model, keep tokens in hosting secrets, never commit credentials, and document provider quota, data handling and limitations. The project is intentionally local-first to avoid paid API dependency.
