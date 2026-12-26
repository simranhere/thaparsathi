# ThaparSathi • UCS551

A multilingual campus service classifier with a FastAPI web app, an Atelier-style interface, a manual NumPy neural network and a comparative study of 50 model configurations. Use the directory to navigate TIET links or ask “Hostel di fees kinni aa?” and expand **Compare both models**. Replies are fixed English guidance. The app has no access to personal records, live notices or current fees.

## Run on a Mac

Extract the whole archive. Keep source.bundle alongside the thaparsathi directory. In Terminal, open that directory. With Python 3.12 available, run:

```bash
bash Start.command
```

This installs the web dependencies in .venv and starts http://127.0.0.1:8000 with local SQLite. Press Ctrl+C to stop. On other platforms use a Python 3.12 virtual environment, install requirements.txt and run python server.py. Training dependencies are separate.

## GitHub and Vercel

1. Install Git and [GitHub CLI](https://cli.github.com/) if needed. From the extracted thaparsathi folder run **bash Publish.command**. It prompts for GitHub login on your machine, restores the supplied commit from the adjacent bundle, creates a private repository named thaparsathi-ucs551 and pushes main. It will not overwrite a configured remote. To choose another unused name run bash Publish.command my-repo-name. Only the committed snapshot is pushed. The script configures GitHub CLI as a Git credential helper.
2. Open [Vercel New Project](https://vercel.com/new). Authorize access to this repository, select Import and keep the repository root. Use FastAPI detection with the default build and output settings. The top-level server.py exports app. Vercel deploys frontend and API on one origin. Do not choose a static site preset or configure a separate backend URL.
3. For persistent features, attach a Postgres database such as Neon via Vercel Storage or Marketplace. Choose the appropriate plan and region yourself. Ensure the production project has a server-only DATABASE_URL or POSTGRES_URL with a pooled PostgreSQL connection string. Use the provider's TLS settings. Use a separate test database for previews. Never paste credentials into source, GitHub issues or chat. Redeploy after adding variables. The database role needs table creation permission on first use. Set up one dedicated database for this app.
4. Visit /api/health on the deployment. Expect status ok, storage postgres and intents 10. If storage is preview, the database URL is missing. Chat, the report, model comparison and browser-only saves work in that mode. Feedback and contributions require a database. Existing browser-only saves do not migrate. Check the Actions tab for database and Chromium test results.
5. Confirm the four sample paths manually: ask a question, compare predictions, save and reload, submit a fictional example via Contribute and withdraw it from the same browser. On each subsequent push, inspect the Vercel deployment and the GitHub checks. Configure branch protection or deployment checks separately if you want publication gated by tests.

If gh is unavailable, import the code via Git instead. From the folder containing source.bundle, use **git clone source.bundle campus**. Create an empty private repository in GitHub, change into campus, set origin to its HTTPS URL with git remote set-url origin, and push with git push -u origin main. Keep the repository private until you have permission to share the adapted coursework.

## Project map

| Path | Purpose |
| --- | --- |
| web/atelier.css | Adapted tokens, gradients, stitched cards, ruler and pinstripes from the supplied Atelier frontend |
| web/index.html, web/app.js, web/style.css | Responsive chat, saved answers, directory, consent and comparison table |
| engine.py | Character TF-IDF plus multinomial NB and word TF-IDF plus scratch L1 DNN |
| server.py, storage.py | FastAPI routes, browser-scoped session and SQL storage |
| research/ | Lab notebooks, raw and processed examples, training scripts, results and Report.pdf |
| research/export_net.py | Refit and export the 48/24 ReLU model and verify its held-out predictions |
| .github/workflows/checks.yml | CI with SQLite, PostgreSQL, simulated Vercel preview and two Chromium viewports |

Atelier's tailoring business logic and separate Node deployments are omitted. The same-origin web client uses plain JavaScript so it can call Python inference directly. The supplied lab activations are adapted in research/network.py. The binary example becomes multiclass softmax cross-entropy with manual gradients. See GUIDELINES.md for every assignment task.

## Data handling

This is classroom software with a 30-day per-browser cookie, not a campus authentication service. Users sharing a browser profile can read that profile's saved items. Chat requests are processed in memory. Saved questions, topic votes and explicitly contributed questions use separate tables. Clearing cookies loses access to stored items without erasing them. Decide retention, access and cleanup before inviting students. Do not enter personal information. Use Vercel deployment protection for a private demo where available, and configure abuse controls before public collection.

On a trusted host, configure the same private database environment variable and run python export.py once to write review.csv. Review consent, remove identifiers, independently check labels and assign group-disjoint splits. Follow research/README.md. Withdrawals cannot recall prior exports. Keep all participant data and derived artifacts out of Git. Perform survey retraining in an isolated private copy without a Git remote, as it rewrites tracked data, models and report files. The default sample project uses synthetic data throughout.

## Verification

Install httpx in the app environment and run python test_app.py and python test_preview.py. To test a live deployment without writing records, run python check_live.py https://YOUR-DOMAIN. For training use research/requirements.txt separately. The full experiment is python run.py from research/. After retraining, review the report narrative, counts, demo text and test fixtures before use. The status of a fresh unconnected checkout is local only.

References: [Vercel FastAPI](https://vercel.com/docs/frameworks/backend/fastapi), [Vercel PostgreSQL](https://vercel.com/docs/postgres), [GitHub integration](https://vercel.com/docs/git/vercel-for-github).

If GitHub denies a push because of workflow permissions on an existing CLI login, run gh auth refresh -h github.com -s workflow and then git push -u origin main from the repository. The workflow permission is for .github/workflows/checks.yml. If the server is slow to start, wait for the Uvicorn startup message and reload the browser.
