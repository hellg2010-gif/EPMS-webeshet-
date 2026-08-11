# AURION EPMS Companion – PWA Shell (v1.3)

## Architecture (Online + Offline)

```
┌─────────────────────────────────────────────────────────┐
│                     User's Browser                       │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────┐ │
│  │ UI (HTML/CSS)│  │ Rule / State │  │ Service Worker │ │
│  │ Role views   │──▶│ localStorage │──▶│ Cache + offline│ │
│  │ Modules      │  │ IndexedDB    │  │ content packs  │ │
│  └──────────────┘  └──────────────┘  └────────────────┘ │
│         ▲                                     │          │
│         │ optional when online                │          │
│         ▼                                     ▼          │
│  version.json  ←── aurionglobal.online ──→ content packs │
└─────────────────────────────────────────────────────────┘
```

### Design principles kept
- **Offline-first**: Service Worker caches the shell. App works indefinitely without network after first load.
- **Self-updating content**: When online, the app can fetch a remote `version.json` and later download content packs without reinstalling.
- **No mandatory backend**: Login is currently local (demo). Production can swap to Bank SSO or a controlled endpoint while keeping the same UI.
- **Role-based**: Same four roles as the CLI (worker / supervisor / admin / executive).

### Current status
- Working offline-capable shell with login, module navigation, and update-check button.
- Full interactive engines still live in the Python CLI (`../main.py`). Next step is porting the pure-JS rule engines (Goal, Feedback, Competency, Succession, Learning) so the PWA becomes completely self-contained.

### How to try it
1. Serve the `pwa/` folder with any static server (or open `index.html` directly – some browsers restrict SW on file://).
2. Or from the project root: `python -m http.server 8080 --directory pwa`
3. Open http://localhost:8080 and install as PWA if desired.

### GitOps + content flow
The same `content/packs/version.json` used by the GitHub Action can be published to `https://aurionglobal.online/epms/version.json`. Both the CLI and the PWA can then detect and pull updates.
