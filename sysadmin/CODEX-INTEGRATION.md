# v123.0 integration addendum

Copy the complete cumulative runtime into `sysadmin/` through a reviewed merge. Preserve all existing portfolio files and links. Test `#azure-studio`, `#google-studio`, `#cloud-incident`, `#command-glossary?provider=azure`, `#command-glossary?provider=google`, both provider curricula and all eight decision workflows. Run `npm test` (262 expected passes) and the browser smoke script. Prior GitHub 403 remains a blocker; no remote change is claimed.

# v121.0 integration addendum

This cumulative release includes generated JavaScript command catalogs under `data/command-library/`. Keep those `.js` files, `src/`, `styles/`, `index.html` and `manifest.json` together inside `sysadmin/`. The HTML/CSS/JavaScript runtime has no Python or cloud SDK dependency. `generate-aws.py` and `build-curated.py` are optional build-time provenance tools, not required to run or deploy. Include upstream Botocore license/notice from `docs/third-party/` in any redistributed copy of the SDK-derived data.

Run `npm test` (249 expected passes), serve over HTTP and run the updated Chromium smoke test on a normal browser before committing. Review all diffs. Do not overwrite an existing `sysadmin/` directory automatically, and preserve the portfolio navigation. The master tab is `#command-glossary`; module-specific links use `#command-glossary?module=41` or a different valid module ID. `#command-study` uses the active glossary filters. Legacy `#glossary-N` links from v101.0 remain valid. Browser and vendor qualification are not complete. See `docs/qualification-v121.md`.

# Cyber Portfolio integration — v101.0 RC1

Target: `MLavoie6927/MLavoie6927.github.io` on its GitHub Pages source branch (previously `main`; verify current deployment configuration). The prior GitHub connector returned HTTP 403 when attempting writes. This package does not assert a deployment or bypass that permission boundary.

## Safe local integration

- Work from a clean branch/checkout with a verified baseline. Preserve all existing portfolio files, navigation and styling.
- Run `node tools/integrate.mjs /absolute/path/to/portfolio` from the extracted source to preview. The helper requires the known General IT navigation marker or an existing SysAdmin link; it aborts if a `sysadmin/` directory already exists. If a directory already exists, compare manifests and perform a reviewed merge on a clean branch instead.
- Run `node tools/integrate.mjs /absolute/path/to/portfolio --apply` only after review. The helper copies `index.html`, `manifest.json`, `src`, `data`, and `styles` to the new `sysadmin/` directory and adds a single navigation link to the existing root landing page. It does not commit or push. Do not replace the root landing page with the academy HTML. Keep all relative imports and the IndexedDB namespace.
- Inspect `git diff` and `git status`; review the exact landing page modification and newly installed runtime. Run `npm test` in the extracted release and the supplied browser smoke suite against a local copy. Test both the landing page and `sysadmin/` at the actual deployment base path. Verify existing portfolio functionality before authorized commit and push.
- Verify the live Pages build, page title, CSS/JS load, the SysAdmin landing link, mobile navigation, themes, persistence and local-only simulation. Do not claim deployment without verifying the actual site.

## New acceptance routes

`#m81`, `#m95`, `#recoveryconsole`, `#recoverytools`, `#shifts`, `#exams`, `#projects`, `#runbooks`, `#roadmap` and the compound recovery scenarios. Run the older browser smoke checks as well. Check keyboard focus, mobile widths, color contrast, labels, output announcements and IndexedDB persistence in multiple browsers. Test exam reload and shift reload. The node render adapter checks route generation only and cannot establish real browser layout or interaction fidelity.

## Constraints

No backend, external API keys, real tenant credentials, shell execution, or telemetry collection. Add no new remote dependency. Existing portfolio content is not included and has not been changed in this package. The prior 403 is an authorization blocker, not a request to circumvent it.

## Milestone 101.0 acceptance additions

Verify `#command-glossary` and legacy `#commands`, search/filter/reset/page controls, linked entry details, contextual cards in all module and lesson views, workflow descriptions and fill buttons in labs and shifts, and global search. New runtime files are `data/command-glossary.js`, `data/command-additions.js`, and `src/glossary-view.js`; existing source files and state are preserved with additive view changes. For an installed v100.0, review and merge the new and changed runtime files on a clean branch; the integration helper intentionally refuses overwriting existing directories. No deployment is claimed.
