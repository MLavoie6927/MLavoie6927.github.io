# Milestone 101.0 — command coverage qualification

**Status:** Initial implementation and structural qualification passed; external browser and expert reference audit pending.

| Acceptance criterion | Evidence |
|---|---|
| Preserve baseline references | All 256 entries retain original syntax and notes. |
| Document every supported simulator command | 257/257 indexed; every lab workflow covered. |
| Contextual command cards | 90/90 modules; minimum 3 entries per module; 288 lesson routes linked. |
| Master glossary | 553 distinct examples; case-insensitive search, module and type filters, pagination. |
| Real vs synthetic | Clearly labeled; no added executable handlers. |
| Regression | 236 Node tests passed; 0 failed; 953 routes rendered with a minimal DOM adapter. |
| Local HTTP | Runtime assets served HTTP 200. |
| Real browser | Blocked by ERR_BLOCKED_BY_ADMINISTRATOR; test script included. |
| GitHub | Not deployed; previous write-permission error remains unverified. |

Scope: the glossary is complete for the existing exact simulation allowlist and original command reference, plus selected new vendor commands, query expressions and code examples. It is not a complete inventory of all OS/vendor commands, switches, or every possible combination. Module associations are curated; exact lesson mentions are detected structurally, not an exhaustive natural-language extraction. Model actions describe simplified synthetic state, not real operating system behavior. No comprehensive technical or current-version vendor reference review, WCAG certification, or real-browser visual qualification has been performed.

See `glossary-coverage.json`, `unit-test-results-v101.txt`, `http-test-results-v101.txt` and `browser-test-results-v101.txt` for evidence. Prior qualification reports remain historical records.
