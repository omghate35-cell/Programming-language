# Titan Language Lab

A Streamlit playground and beginner's guide for Titan, a small teaching language with variables, arithmetic, comparisons, conditionals, and loops.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

The interpreter has no dependency on Python `eval`; programs are tokenized, parsed, and run in a bounded interpreter.

## Google sign-in and user database

The app uses Streamlit's OpenID Connect support with Google. In Google Cloud Console, create an OAuth client ID for a web application and add the app's callback URL as an authorized redirect URI:

- Local: `http://localhost:8501/oauth2callback`
- Deployed: `https://<your-app-domain>/oauth2callback`

Add these values to `.streamlit/secrets.toml` for local development (or the app's **Secrets** settings when deployed):

```toml
admin_emails = ["omghate35@gmail.com"]

[auth]
redirect_uri = "http://localhost:8501/oauth2callback"
cookie_secret = "replace-with-a-long-random-secret"
client_id = "your-google-oauth-client-id"
client_secret = "your-google-oauth-client-secret"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

Use the deployed callback URL in `redirect_uri` when deploying. Keep `secrets.toml` and all OAuth credentials private.

The optional top-level `admin_emails` list grants database-download access to those Google accounts. Only listed accounts see the **Download user database** button in the sidebar. Treat the downloaded file as sensitive personal data; omit the setting to disable database downloads.

After sign-in, the app saves the Google account subject, email, name, profile photo URL, login type, account creation time, last login time, and login count in a SQLite `users` table. It does not save Google passwords or OAuth tokens. The default database is `users.sqlite3` in the project folder; it is excluded from Git because it contains personal account data. Set `TITAN_USER_DB` to choose another path. The database is local to the app host, so use a managed persistent database for deployments that need durable storage across host restarts or multiple app instances.

## Deploy on Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository.
3. Set the main file path to `app.py`.
4. Add the `[auth]` settings from above to the app's Secrets, using the deployed callback URL.
5. Deploy. Streamlit installs the packages from `requirements.txt`.

## Titan quick start

```titan
total = 0
for (i = 1; i <= 5; i = i + 1) {
    total = total + i
}
```

Open the **Learn** page for syntax examples and **Practice** for guided challenges. The Playground shows final variable values and lets you inspect the token stream.

Supported operators: `+`, `-`, `*`, `/`, `==`, `<`, `>`, `<=`, and `>=`. Use `#` to start a comment. A program is limited to 10,000 interpreter operations per run.
