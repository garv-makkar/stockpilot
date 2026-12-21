# Local setup

## Python environment

Install Python 3.12 or newer and uv. Run commands from the repository root so the settings loader finds the local `.env` file. `uv sync --locked` creates the environment in `.venv` using the committed lockfile. [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)

```powershell
uv sync --locked
uv run --locked pytest
uv run --locked python -m app.cli --message 'What is a balance sheet?'
```

For the browser-accessible API, launch Uvicorn and open the [API documentation](http://127.0.0.1:8000/docs).

```powershell
uv run --locked uvicorn app.backend.main:create_app --factory --host 127.0.0.1 --port 8000
```

While it runs, use a second terminal to send a request.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/chat -Method Post -ContentType 'application/json' -Body '{"message":"What is free cash flow?"}'
```

## Model configuration

Demo mode works with the built-in defaults. To persist model settings, run `Copy-Item .env.example .env` if you have no `.env`, then edit your local copy. Restart the CLI or API after changing settings.

### Ollama

Make sure Ollama is running and choose an installed model from `ollama list`. If the model you want is missing, pull it with `ollama pull <model>`. The sample configuration uses `qwen3.5:9b`. [Ollama setup](https://docs.ollama.com/quickstart)

```dotenv
STOCKPILOT_PROVIDER=ollama
STOCKPILOT_OLLAMA_MODEL=qwen3.5:9b
STOCKPILOT_OLLAMA_BASE_URL=http://127.0.0.1:11434
```

PowerShell variables are handy for a temporary override. After the smoke test, remove that session override with `Remove-Item Env:STOCKPILOT_PROVIDER`.

```powershell
$env:STOCKPILOT_PROVIDER = 'ollama'
uv run --locked python -m app.cli --message 'Explain the difference between revenue and profit.'
```

### Hosted model

In `.env`, set `STOCKPILOT_PROVIDER=openai`, the provider's model identifier in `STOCKPILOT_OPENAI_MODEL`, and its API base URL in `STOCKPILOT_OPENAI_BASE_URL`. Use its chat-completions API root, typically ending in `/v1`. Set `STOCKPILOT_OPENAI_API_KEY` to a key obtained from that provider. Keep the credential in your local environment or ignored `.env` file. Prompts sent in this mode go to the configured provider.

`STOCKPILOT_TEMPERATURE` and `STOCKPILOT_TIMEOUT_SECONDS` apply to model providers. Model-dependent parameters such as temperature depend on endpoint support.

## Connect GitHub

Create an empty private repository at [GitHub New Repository](https://github.com/new). Leave the GitHub README, license, and gitignore options unset so the first push can use your local history. Install GitHub CLI if needed, then authenticate over HTTPS in the browser and configure it as Git's credential helper. [GitHub CLI login](https://cli.github.com/manual/gh_auth_login) · [Git credential setup](https://cli.github.com/manual/gh_auth_setup-git)

```powershell
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git --hostname github.com
git status --short
git check-ignore .env data/documents/report.pdf local.sqlite3
git remote -v
```

When `origin` is unset, substitute your GitHub owner and repository name in the following commands. If the remote already exists, verify its URL before pushing.

```powershell
git remote add origin https://github.com/YOUR-OWNER/stockpilot-ai.git
git push -u origin main
```
