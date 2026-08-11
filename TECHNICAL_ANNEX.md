# AURION EPMS AI Companion – Technical Annex for IT Team

**Version:** 1.0  
**Date:** 10 August 2026  
**Audience:** Shabelle Bank IT / Digital / HR Systems team

---

## 1. Purpose

This annex describes the technical architecture, data model, security model and integration approach of the AURION EPMS AI Companion so that the Bank’s IT team can evaluate, host or extend it.

---

## 2. Runtime Characteristics

| Attribute | Value |
|-----------|-------|
| Language | Python 3.10+ (standard library only for core) |
| Storage | SQLite (single file) – fully offline capable |
| External dependencies | None required for core educational & simulation functions |
| Deployment options | CLI today → Progressive Web App (PWA) → optional internal server |
| Network requirement | None for core functions; optional for content updates |

---

## 3. Data Model (Simplified)

**Key entities:**
- `competencies` – Bank’s Competency Directory (importable)
- `employees` – basic profile + current competency scores
- `goals` – strategic objective + generated/edited KPIs
- `assessments` – competency ratings + evidence
- `feedback_sessions` – conversation text + quality scores
- `critical_roles` – succession roles + candidates + readiness
- `learning_progress` – modules completed, quiz scores, certificates

All practice data stays local unless the Bank enables an optional encrypted sync.

---

## 4. Core Algorithms (Pseudo-code summary)

### Goal Cascading
```
theme = detect_theme(strategic_objective)
templates = load_templates(theme)
for each template:
    smart_score = score_SMART(title + target)
    shariah_score = score_Shariah_keywords(objective + title)
    alignment = weighted(smart, shariah)
    emit KPI(title, weight, target, alignment)
```

### Feedback Coach
```
pos = count(POSITIVE_MARKERS in text)
cons = count(CONSTRUCTIVE_MARKERS in text)
spec = count(SPECIFICITY_MARKERS in text)
balance = distance_from_ideal_ratio(pos, cons)
quality = weighted(balance, specificity, marker_density)
return scores + strengths + suggestions
```

### Succession Readiness
```
score = 0.30*performance + 0.25*potential + 0.30*competency + 0.15*experience
if ready_candidates <= 1 → flag single_point_of_failure
generate primary / accelerated / emergency scenarios
```

---

## 5. Security Model

- **No mandatory cloud authentication** for educational use.
- All simulation data stored in local SQLite file.
- Role-based views (Employee cannot see executive succession heatmap).
- Future PWA version will use standard browser security + optional Bank SSO.
- Optional sync (if enabled) must be under Bank-controlled endpoint with TLS + encryption at rest.

---

## 6. Integration Philosophy

**Primary (recommended for start):**  
Excel / CSV templates that mirror the Bank’s current EPMS forms.  
Managers practice inside the Companion → copy final ratings/goals into whatever system they already use.

**Secondary (future):**  
Thin REST API exposing the same scoring services so a future modern HRIS can call them.

**No forced replacement** of any existing core banking or HR system is required.

---

## 7. Alignment with Shabelle Digital Direction

- Supports **operational efficiency** by reducing inconsistency and re-work in performance cycles.
- Supports **digital culture** through a low-bandwidth, mobile-friendly tool usable in branches.
- Supports **governance** by creating a clear, auditable practice trail and succession visibility.
- Works alongside (not against) the Bank’s existing digital channels and any future HRIS.

---

## 8. Recommended Next Technical Steps

1. Review this prototype with HR + IT.
2. Import real Competency Directory via simple JSON/CSV.
3. Decide whether to keep pure offline or add Bank-controlled sync.
4. Plan PWA packaging (same engines) for wider staff access.
5. Map Excel templates to the exact forms currently used in Shabelle EPMS.

---

**Contact for technical clarification:** AURION Professional Services  
August 2026
