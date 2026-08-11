# GitOps Update Workflow & Secrets Management

## How the self-update works

1. A remote `version.json` is published (ideally at `https://aurionglobal.online/epms/version.json`).
2. GitHub Action (`.github/workflows/content-update.yml`) runs daily or on demand.
3. `scripts/check_manifest.py` compares local vs remote version.
4. If remote is newer, a Pull Request is opened automatically for human review.
5. After merge, both the CLI and the PWA can consume the new content.

This is **GitOps**: changes are proposed as code, reviewed, then applied. No silent auto-patching of production code.

## Publishing a real version.json on aurionglobal.online

Upload these two files (via WordPress media, SFTP, or your hosting panel) under a public path such as `/epms/`:

- `version.json` (see `content/packs/version.json`)
- Optional: `content-pack-1.4.0.json` containing additional learning modules

Example minimal version.json:

```json
{
  "version": "1.4.0",
  "released": "2026-08-11",
  "notes": "Your release notes",
  "content_url": "https://aurionglobal.online/epms/content-pack-1.4.0.json",
  "min_app_version": "1.3.0"
}
```

Once the URL returns valid JSON, both the CLI menu option 9 and the PWA “Check for content updates” button will see it.

## GitHub Actions Secrets & Variables

| Name | Type | Purpose |
|------|------|---------|
| `GITHUB_TOKEN` | Automatic | Already available – used to open PRs |
| `EPMS_MANIFEST_URL` | Repository Variable (optional) | Override the default manifest URL |

### How to set a variable
1. Repo → Settings → Secrets and variables → Actions → Variables
2. New repository variable → Name: `EPMS_MANIFEST_URL` → Value: your full URL

No private secrets are required for the basic public-manifest flow.  
If you later add a private content endpoint or a signing key:

- Store the private key / API token as a **Repository Secret** (never a variable).
- Reference it in the workflow as `${{ secrets.MY_SECRET }}`.
- Never commit secrets; never log them.

## Local test of the checker

```bash
python scripts/check_manifest.py \
  --local content/packs/version.json \
  --remote https://aurionglobal.online/epms/version.json
```

## Production hardening notes

- Sign the version.json with a private key and verify the signature before applying content.
- Prefer content-only updates over code auto-updates.
- Keep the Action’s permissions minimal (`contents: write`, `pull-requests: write`).
