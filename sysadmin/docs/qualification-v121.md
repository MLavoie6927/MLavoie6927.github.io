# ATLAS 121.0 RC1 — command expansion and interface qualification

## Scope and provenance

The v101.0 source was preserved as the baseline. The 20 improvement milestones 102–121 are addressed at initial implementation depth. This is not a production-certified system administration tool. It is a local static training/reference application.

The merged dictionary has **7,691 distinct normalized entries**, up from 553 (+7,138). The count includes **5,991 AWS operation templates**, 1,248 reference-only entries, 195 expressions/markup/script constructs, 70 real-looking syntax entries supported by a simplified simulator, and 187 ATLAS-only entries. The total does not mean 7,691 distinct executables or 7,691 live-verified commands. 257 simulated commands are unchanged. 90 curriculum sections, 288 lessons, 104 labs and prior course content remain. 116 web-engineering reference entries document HTML, CSS and JavaScript separately from shell commands.

- The curated catalog (`data/command-library/curated.txt`) has 1,276 authored examples before deduplication. Entries have operating context and reference links; the entire catalog has not been independently executed against each vendor version. These are example commands, often with fictional resource names, paths, IDs or addresses. Review product-specific permissions, versions and context before use.
- The AWS catalog (`data/command-library/aws-models.js`) contains 5,996 distinct generated API operation templates from **Botocore 1.43.18**, representing 332 installed service models before merge. The service and API version, operation family, help command, required and optional input field names and types are retained. The operation names are transformed using Botocore's CLI-style naming conversion. AWS CLI v2 is not installed here and service aliases, custom CLI parameters, CLI support, regional availability, IAM, output behavior, required nested members, pricing and product lifecycle are not independently validated. The glossary labels these as templates; they are not ready-to-run commands. Some AWS operations have additional required flags, positional arguments or conditions not represented by API metadata. For operations with required fields, `request.json` is a placeholder file; build a valid request from local help and API schema. List/Get/Describe naming is not a promise of no cost or no side effects. Sensitive and streaming operation classes are intentionally omitted, but authorized use and output handling still matter.
- AWS documentation entry points: https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-skeleton.html and https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-help.html. Per-operation source links are derived from the CLI reference URL pattern; individual links have not been checked. The SDK's local documentation metadata provides compact excerpts; upstream license and notice are in `docs/third-party/`.
- The generators are development-only Python tooling and never execute AWS APIs. The website is HTML/CSS/JavaScript, with no Python runtime, external network clients, authentication requests or live administrative execution.

## Milestones 102–121

| Milestone | Implementation |
|---|---|
| 102 | Windows CMD: desktop, process, service, event, disk, boot and networking references |
| 103 | PowerShell and Server Manager: core cmdlets, CIM, event, storage, network and hardening references |
| 104 | Active Directory, Group Policy, directory protocols and Graph/Entra references |
| 105 | Linux distro, packages, services, processes, permissions, SELinux/AppArmor and diagnostics |
| 106 | BSD, Solaris, AIX, macOS and specialized systems |
| 107 | TCP/IP, DNS, time, firewall, packet-file analysis, switching and routing references |
| 108 | RAID, LVM, ZFS, SAN/NAS, VMware PowerCLI, Hyper-V, KVM and Proxmox |
| 109 | AWS API model-backed operation templates, parameter names/types, source/help metadata |
| 110 | Azure, Google Cloud and OCI CLI examples |
| 111 | Docker, Podman, Kubernetes, Helm, Argo CD, Flux and OpenShift |
| 112 | IIS, NGINX, Apache, HAProxy, JVM, .NET, Node, PHP, RabbitMQ and Kafka |
| 113 | PostgreSQL, MySQL, SQL Server, Oracle, MongoDB and Redis |
| 114 | Microsoft 365, Exchange, SharePoint, Teams, Intune and security references |
| 115 | Monitoring, telemetry, automation, CI/CD, backup, disaster recovery and physical systems |
| 116 | HTML semantic markup, CSS layout/accessibility and JavaScript/Web APIs |
| 117 | Semantic HTML shell, search controls and header shortcut |
| 118 | Responsive glossary, command cards, parameter grid, theme and print CSS |
| 119 | Indexed lookup/search, stable legacy IDs, 30-card pagination and bounded section previews |
| 120 | Saved commands, copy syntax, filter-linked flashcards, alphabetical navigation and page jumps |
| 121 | Regression, schema coverage, DOM rendering, static CSP and HTTP verification; browser/vendor audit outstanding |

## Validation and remaining qualification

- 249 Node tests passed, 0 failures. Covers original 104 lab workflows, all original command IDs and simulator entries, normalized uniqueness, section coverage, template parameter metadata, escape behavior, filters, favorites, study cards, pagination and existing integration fixture tests. No claim of real-world operation verification.
- Minimal DOM adapter renders all 8,092 core/lesson/module/glossary routes (see manifest for exact count); this is not visual/browser qualification.
- HTTP checks passed for application entry, JavaScript modules, expanded catalog and stylesheet. Chromium browser test failed at initial navigation with `ERR_BLOCKED_BY_ADMINISTRATOR`; cannot establish live browser visuals, accessibility, clipboard or IndexedDB persistence in this environment. Test script is included for the local normal browser environment.
- No GitHub deployment was performed. Previous write attempt returned 403. Existing portfolio remains unchanged.
- Initial data bundle increased by about six MB uncompressed. Pagination bounds the DOM size but the catalog is still loaded at startup. Network latency, mobile memory and performance on actual GitHub Pages require measurement. New routes are stable within this release; the 553 legacy glossary IDs were deliberately retained. Future releases should freeze the complete current ID mapping before adding entries.
- This release is not exhaustive vendor coverage and does not meet all original academy content-volume goals outside the glossary. Full browser, accessibility, security, vendor CLI and live deployment qualification remain release gates.
