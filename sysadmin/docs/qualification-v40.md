# Milestone qualification matrix — v20.0 preview

| Milestone | Implemented | Remaining scope |
|---|---|---|
| 1 | Standalone shell, ESM modules, curriculum schema, handoff | Actual host repository integration |
| 2 | Dashboard, expandable category navigation, breadcrumbs, responsive CSS, theme | Visual QA, customizable layout |
| 3 | Lessons, quiz scoring, recommended prerequisites, progress, bookmarks and four paths | Rich assessments, full prerequisite enforcement |
| 4 | Local substring search over lessons, command and error records | Ranking, dedicated protocol index, lazy chunk loading, richer references |
| 5 | Shared simulation model, audit event history, IndexedDB, deterministic scenario checks, tests | General event bus, virtual filesystem, full browser test pass |
| 6 | CPU lessons, CPU incident, PCIe calculator related to architecture | Interactive CPU scheduler/cache visualization |
| 7 | Memory and ECC lessons, memory and DIMM labs, commit calculator | Detailed paging and allocator simulation |
| 8 | Server hardware lessons, thermal/driver labs, PCIe estimator | Full motherboard and component simulator |
| 9 | Firmware lessons, UEFI and Secure Boot labs | Real firmware qualification, boot-chain visualization |
| 10 | Kernel, process, IPC, driver lessons and selected diagnostics | Kernel scheduling and IPC simulator |
| 11 | Desktop deployment, profiles, recovery and device lessons | Full desktop provisioning simulator |
| 12 | Server roles, remote management, lifecycle lessons and role lab | Full Server Manager interface and deployment simulator |
| 13 | Registry, service, scheduled task, logs, WMI/CIM lessons; selected labs | Full registry editor, real event schema and WMI model |
| 14 | Performance lessons and synthetic host metrics | Historical counter graphs, crash-dump analysis lab |
| 15 | PowerShell-style exact-command terminal, knowledge checks, recovery lessons | General PowerShell parsing, virtual filesystem, WinRE lab |
| 16 | Forest/domain/DC/site/FSMO lessons, directory state view | Multi-domain topology and FSMO simulation |
| 17 | User, OU and group labs; delegation, ACL and gMSA lessons | General directory editor and effective ACL engine |
| 18 | GPO link/apply lab, precedence and filtering lessons | Detailed inheritance, precedence, security and WMI filter evaluation |
| 19 | Replication, certificate and time labs; protocol/trust/recovery lessons | Real LDAP/Kerberos/PKI protocols and forest restore workflows |
| 20 | Entra, protocols, MFA, conditional access, hybrid sync and PIM lessons and selected labs | Full tenant simulator, role scope and token validation engine |

## Verification

- `npm test`: 34 passed, 0 failed. Includes 24 complete lab command sequences, dependency propagation, unsupported input rejection, prerequisites, order checks, curriculum and command schema and calculators.
- Local HTTP: 200 for index and app.js; response bytes matched local files.
- Browser: attempted Chromium navigation through Playwright; browser returned `net::ERR_BLOCKED_BY_ADMINISTRATOR` before page rendering. UI and IndexedDB interaction tests are not verified. No screenshot is supplied.
- Syntax: `node --check` on JS source and tests.

## Known limitations

The curriculum is an initial 61-lesson collection rather than the 2,000-lesson final roadmap. Vendor documentation URLs are entry points, not independently verified version-pinned citations. Command examples and explanations have not been independently audited. Security controls are training models, not enforcement products. A lesson quiz is one question; lab scoring requires an ordered sequence and final condition but does not model every alternative workflow. A user can perform actions before the assessed sequence, so these checks are not exam-grade controls. Browser storage is not protected from other same-origin scripts. There is no multi-user sync, backend, real hardware or cloud integration. No WCAG conformance or production readiness claim. Milestones 21–100 have not been implemented.

## Version 40 expansion qualification
Each milestone has three new lessons and an initial stateful scenario. Scope gaps are explicit; these are not fully qualified production simulators.

| Milestone | Initial lab | Still required |
|---|---|---|
| 21 | Repository trust | Installation and package transaction simulation |
| 22 | File ACL | General virtual filesystem, users and sudo rules |
| 23 | Web service | Unit dependency graph, cgroups and timers |
| 24 | SELinux context | Full policy and SSH/firewall recovery model |
| 25 | BSD service | Platform-specific AIX/Solaris/macOS consoles |
| 26 | Default route | Full IPv6 subnet and transport model |
| 27 | DHCP exhaustion | DNSSEC, DHCP lease and IPAM editors |
| 28 | VLAN trunk | Switch fabric and dynamic routing simulation |
| 29 | Approved flow | VPN and AAA state machines |
| 30 | Backend probe | Topology editor, packet viewer, SDN/SD-WAN |
| 31 | Missing mount | Partition and filesystem editing |
| 32 | Degraded mirror | Array rebuild lifecycle and graphical editor |
| 33 | Storage path | SAN fabric and NAS permission models |
| 34 | Thin pool | Snapshots and object storage operations |
| 35 | Quota | Detailed IOPS/SMART and disk recovery console |
| 36 | Port group | VMware inventory and migration console |
| 37 | Checkpoint | Hyper-V full VM lifecycle and Replica |
| 38 | KVM guest | libvirt and Proxmox GUI lifecycle |
| 39 | Cluster headroom | Template, clone, VDI and placement models |
| 40 | Guest recovery | Full VM provisioning, lifecycle, dynamic host failures |

Browser smoke testing blocked by environment policy. 59 Node tests passed; see unit-test-results.txt. No independent curriculum or accessibility audit completed.
