# What to look for in the staged diff

Read every staged file, names included. A pattern finds candidates; the context decides.

**File names:** `.env*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `auth.json`, `token.json`, and any JSON or config named after credentials, a service account, a secret or a key.

**Contents:**

- a value assigned to something called key, secret, token, password or private key;
- known prefixes: `AKIA`, `AIza`, `ya29.`, `ghp_`, `ghs_`, `github_pat_`, `sk-`, `xoxb-`, `xoxp-`, `glpat-`;
- a URL or connection string with a user and a password;
- `-----BEGIN … PRIVATE KEY-----`;
- personal data: names with e-mail, phone or address, and national identifiers in the formats of the countries the project handles (CPF and CNPJ in Brazil);
- internal hosts, private URLs, and real user data in fixtures, logs or screenshots.

**Not a leak:** a placeholder, a reference to an environment variable, an example in documentation, an obviously fake value in a test.

Report a confirmed secret, a suspicious file name and an uncertain match separately, with the value masked. A secret that was ever pushed has leaked, even if the commit was replaced: the maintainer rotates it.
