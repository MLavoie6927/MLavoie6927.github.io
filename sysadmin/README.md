# ATLAS SysAdmin v123.0 RC1 — Azure and Google Cloud specialization

**Current release:** 8,721 normalized glossary entries (1,030 net new), including 623 Azure/Entra/Graph-related and 509 Google Cloud/BigQuery/SecOps-related references. Provider totals include older entries; 534 Azure and 459 Google entries are new. Existing AWS templates are retained but not expanded. 325 lessons and knowledge checks, including 37 new cloud incident-driven lessons, and eight new evidence-led decision labs (four per provider) in addition to 104 existing terminal labs. All 7,691 v121 glossary IDs are retained.

Open `#azure-studio` or `#google-studio` from the landing dashboard or sidebar. The glossary supports `?provider=azure` and `?provider=google`, category filters, copy, save, and contextual links. Run `npm test` (262 passes), `npm run serve`, and visit the application over HTTP. See `docs/qualification-v123.md`.

References are curated, not a full vendor CLI index, not verified by installed Azure CLI or gcloud (neither installed here). Bare command paths may need flags and values. Query examples require matching table/schema/parser and permissions. All site interactions are offline; no cloud account connection or live changes. Real browser navigation remains blocked by administrator policy; GitHub deployment has not been attempted anew after the earlier 403.

---

# ATLAS Enterprise SysAdmin Academy 121.0 RC1

Cumulative, dependency-free static training application for Marc Lavoie's Cyber Portfolio. This is the integrated release candidate covering the 100-milestone roadmap at initial implementation depth. It is **not** the fully qualified release promised by the original quantitative targets.

## Run and test

1. Install Node.js 22 or a compatible modern Node runtime. No npm dependencies are needed.
2. Run `npm test` for the complete regression and integration fixture suite.
3. Run `npm run serve` and open `http://127.0.0.1:8080/` in a normal browser. Set `PORT` to change the local port. Keep the runtime files together; do not open the HTML via `file://`.
4. For browser qualification, run `python tests/browser-smoke.py` with Playwright and its Chromium installed, while the server is running. The browser test is a development-only optional dependency, not part of the deployed application.
5. For a new portfolio integration, run `node tools/integrate.mjs /path/to/portfolio` to preview the changes. Review the diff and use `--apply` on a clean local branch. See `CODEX-INTEGRATION.md`.

## Content and features

- 90 modules, 288 lessons and original knowledge checks, 7,691 glossary entries (including all 553 v101.0 entries and 256 original references), 52 diagnostic references.
- 104 stateful simulated labs, including five compound scenarios added in this release, 257 allowlisted command handlers.
- 21 role-based learning paths, 15 engineering calculators, 35 runbooks, 8 script examples, 8 capstone briefs, 4 compact shift exercises and 6 practice exam tracks.
- Recovery command center, backup and capacity planning, incident prioritization, scored exams and self-attested capstone evidence tracking.
- Preserved earlier module and lab IDs and existing IndexedDB namespace. No cloud credentials, live systems, real tenants, remote execution or system changes.

All systems and operations are synthetic. Commands labeled Lab are fictional. Existing real-looking commands only support the exact documented simulator syntax. Recovery and capacity tools model simplified assumptions, not verified production engineering. Curriculum references are documentation entry points, not an exhaustive citation or vendor version audit. Practice forms reuse the original lesson questions and are not official certification questions.

## Qualification

249 Node tests passed, including all 104 cumulative lab workflows, a minimal-DOM render adapter for 8,092 routes, safety prerequisites, assessments, and local integration fixtures. HTTP smoke checks passed. Chromium rejected local navigation with ERR_BLOCKED_BY_ADMINISTRATOR, so real-browser behavior, visuals, accessibility, and deployment remain unqualified. GitHub write access was previously rejected; no repository change is claimed. See `docs/qualification.md` and the saved test logs.

## Improvement milestone 101.0

All 90 curriculum modules now include contextual commands, with the exact syntax followed by a description and operating notes. Every lesson links to the relevant module command reference; exact textual mentions are identified separately. Every laboratory and active shift incident shows descriptions alongside the ordered command workflow. The new **Command Glossary** sidebar tab (`#command-glossary`) provides alphabetical entries, search, section and command-type filters, pagination, and linked labs. `#commands` remains a compatible alias. Global search includes the expanded glossary.

This release covers all 257 existing simulator handlers, not every possible command or parameter in every vendor product. References and fictional simulation actions are distinguished, and expert verification of version-specific vendor syntax and examples remains pending. All commands are displayed as text; only existing allowlisted synthetic actions run in the training terminal. See `docs/qualification-v101.md`.

## Improvement milestones 102–121

The expanded master Command Glossary has 7,691 normalized entries, including 5,991 AWS model-derived operation templates, 1,248 reference-only entries, 195 expressions/markup constructs and 257 simulated handlers. It includes 116 HTML/CSS/JavaScript references, technology and source filters, alphabetical navigation, relevance sorting, saved entries, copy controls, flashcards, parameter disclosures and page jumps. Section previews link directly to the complete filtered glossary. All 553 previous glossary IDs are preserved.

AWS templates are generated from installed Botocore 1.43.18 service models, not a live AWS CLI session. They are labeled as templates and may require JSON inputs, local CLI syntax verification, permissions and region checks. They are not independently vendor-verified or executed. The manually authored references cover multiple other technology ecosystems. The website remains static HTML/CSS/JavaScript; Python generators are optional build-time tools only. See `docs/qualification-v121.md`, `docs/glossary-coverage-v121.json`, the third-party license/notice and current test logs for exact scope and qualification.
