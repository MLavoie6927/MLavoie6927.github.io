// Original operational runbooks. Real work requires local authorization and version-specific validation.
const rows=`61|Tenant license assignment|Confirm approved entitlement, usage location and available seats; record existing license/service plan assignment.|Assign through approved group or direct process without changing unrelated plans.|Inspect effective license details and have pilot user verify access.|Remove only newly added assignment if approved; review retention effects before rollback.
62|Mail delivery incident|Record message ID, timestamps, sender, recipient and enhanced status; compare tenant service health.|Correct verified connector or DNS configuration using reviewed change; keep TLS and relay controls intact.|Trace test delivery in both directions and check unauthorized relay remains denied.|Restore exported connector configuration and retain transport logs.
63|External collaboration review|Identify link type, owner, scope, expiry and data sensitivity; inventory existing access.|Revoke the specific unapproved link after owner authorization and preserve intended staff access.|Test from approved staff and unauthorized guest identities; review audit events.|Reissue only approved scoped sharing, not anonymous access by default.
64|Endpoint compliance failure|Collect last check-in, device enrollment, per-setting failure and Conditional Access result.|Correct root setting or sync managed pilot; do not disable global policy.|Verify new compliance evaluation and permitted user access.|Revert specific policy change if pilot fails and document exception with expiry.
65|Patch canary rollout|Confirm applicability, signed package, known issues, backups and restart window.|Deploy to scoped canary group; hold broad rollout until observation criteria pass.|Validate build, reboot, critical applications, failure rates and security controls.|Pause ring; use supported uninstall or recovery procedure if compatible.
66|Firewall baseline drift|Export current rule set; identify required business flows and change owner.|Apply scoped reviewed rule changes, preserve management recovery path and logging.|Test allowed and denied paths and confirm effective policy.|Restore approved previous rules via authorized recovery channel.
67|Vulnerability closure|Verify asset identity, scanner authentication, affected version, exposure and business owner.|Apply approved patch or compensating control after dependency and maintenance review.|Rescan with equivalent coverage; verify version and service health.|Use tested rollback if patch fails; reopen risk and document interim mitigation.
68|Secret rotation|Inventory workload consumers, rotation window and key custody; verify recovery process.|Create replacement in vault, deploy through scoped identity, keep controlled overlap.|Confirm all consumers use replacement and audit access; then revoke old version.|If replacement fails before revocation, restore previous authorized version; otherwise issue fresh secret.
69|EDR sensor recovery|Collect onboarding state, sensor health, last heartbeat and transport errors.|Repair approved agent connectivity or supported configuration; preserve protection.|Send authorized benign telemetry and confirm ingestion with expected device identity.|Revert specific connectivity change if needed; escalate sensor failure without disabling defenses.
70|Privileged role review|Inventory standing roles, business needs, approval workflow and emergency access readiness.|Convert approved accounts to scoped eligible roles with expiry and MFA where supported.|Verify activation, expiration, audit and denied out-of-scope actions.|Use documented emergency access only if necessary and reconcile changes afterward.
71|Alert routing correction|Inspect routing rules, ownership, escalation chain and recent notification failures.|Repair scoped route and send approved test notification.|Confirm recipient acknowledgment, recovery notification and escalation behavior.|Restore previous reviewed routing; assign manual coverage during rollback.
72|Prometheus target troubleshooting|Inspect target status, scrape error, TLS, authentication, service discovery and last sample.|Repair authorized endpoint or discovery setting, preserving scoped access.|Confirm up metric, sample freshness and representative dashboard data.|Restore prior configuration and reload only after syntax validation.
73|Log parser regression|Capture controlled raw samples, parser revision, timestamps and affected source scope.|Test corrected parser against fixtures and deploy to pilot stream; preserve raw data.|Verify expected fields, timestamps, event counts and search visibility.|Restore prior parser; replay only authorized retained data with duplicate handling.
74|Distributed trace loss|Inspect trace propagation, sampling, collector queue and exporter errors; review redaction.|Repair reviewed collector or instrumentation config without exposing sensitive attributes.|Trace a synthetic request across services and confirm correlation.|Restore prior exporter configuration and retain relevant error evidence.
75|NOC latency incident|Collect user symptoms, p95, throughput, errors, capacity and recent changes.|Address verified bottleneck with approved reversible change; avoid masking alerts.|Repeat representative probe; compare latency, errors and saturation.|Undo change if guardrails fail; record incident timeline and escalation.
76|PowerShell automation change|Review scope, command permissions, expected objects, failure modes and version compatibility.|Run read-only validation, then approved canary with explicit error handling.|Check output, exit status, audit and idempotent rerun.|Revert script revision and reconcile any partial changes manually.
77|Scheduled job overlap|Inspect execution times, scheduler policy, service account and lock ownership.|Apply bounded lock or scheduler overlap policy with explicit recovery behavior.|Test concurrent starts and stale-lock handling; check missed execution alerts.|Restore prior policy only with approved manual serialization; reconcile duplicate work.
78|Ansible canary deployment|Inspect inventory, roles, variables, secrets and supported check-mode output.|Apply reviewed playbook to limited pilot; keep secrets out of logs.|Verify effective configuration, service health and unchanged rerun.|Apply reviewed rollback role or restore known-good configuration; check dependent services.
79|Infrastructure plan review|Verify state lineage, lock, provider versions, drift, destructive actions and plan approval.|Apply exact approved current plan under controlled credentials; stop on unexpected state.|Compare resource inventory, service health and subsequent plan.|Prefer reviewed corrective plan; never restore stale state blindly.
80|Release gate failure|Inspect failing test, artifact provenance, environment approval and runner trust.|Correct failure through code review; deploy verified artifact to canary only.|Confirm synthetic probes, error budget and approved promotion criteria.|Revert to compatible known-good artifact or documented forward fix; validate service.`;
export const opsPlaybooks=rows.split('\n').map(line=>{const [m,title,triage,change,verify,rollback]=line.split('|');return {id:'pb'+m,milestone:+m,title,triage,change,verify,rollback}});
export const scriptExamples=[
{title:'PowerShell — read-only service inventory',language:'PowerShell',purpose:'Select structured properties instead of parsing formatted output; fail explicitly.',code:`$ErrorActionPreference = 'Stop'
try {
    Get-Service | Select-Object Name, Status, DisplayName |
        ConvertTo-Json -Depth 3
} catch {
    Write-Error $_
    exit 1
}`,note:'Run locally on an authorized Windows host; no service state changes.'},
{title:'PowerShell — pilot evidence collection',language:'PowerShell',purpose:'Report a fixed allowlisted set of local services and reject unknown names.',code:`param([ValidateSet('DNS','Spooler','W32Time')][string]$Name = 'Spooler')
$ErrorActionPreference = 'Stop'
Get-Service -Name $Name | Select-Object Name, Status`,note:'This reads service status; a missing service must be investigated rather than installed automatically.'},
{title:'Bash — filesystem capacity inventory',language:'Bash',purpose:'Explicitly check failure and retain useful exit status.',code:`#!/usr/bin/env bash
set -u
if ! df -P; then
  printf '%s\\n' 'Filesystem inventory failed' >&2
  exit 1
fi`,note:'Read-only Linux example; use appropriate privilege and avoid sending sensitive mount names externally.'},
{title:'Python — bounded local JSON validation',language:'Python',purpose:'Validate a small fixture rather than executing arbitrary input.',code:`import json
from pathlib import Path

path = Path('fixture.json')
with path.open('rb') as f:
    raw = f.read(65537)
if len(raw) > 65536:
    raise ValueError('Fixture too large')
data = json.loads(raw)
if not isinstance(data, dict) or not isinstance(data.get('healthy'), bool):
    raise ValueError('Expected boolean healthy field')
print('Fixture valid')`,note:'Create an authorized local fixture such as {"healthy": true}; this is not an application runtime dependency.'},
{title:'Ansible — scoped read-only health check',language:'YAML',purpose:'Use explicit inventory group and read-only service facts.',code:`---
- name: Inspect pilot services
  hosts: pilot
  gather_facts: false
  tasks:
    - name: Collect service facts
      ansible.builtin.service_facts:
    - name: Report collected service count
      ansible.builtin.debug:
        msg: "{{ ansible_facts.services | length }} services"`,note:'Review inventory and privileges; do not target all hosts by default.'},
{title:'Terraform / OpenTofu — input validation',language:'HCL',purpose:'Reject unsupported pilot sizes before a plan.',code:`variable "pilot_count" {
  type    = number
  default = 2
  validation {
    condition     = var.pilot_count >= 1 && var.pilot_count <= 5 && floor(var.pilot_count) == var.pilot_count
    error_message = "Pilot count must be an integer from 1 to 5."
  }
}
output "pilot_count" {
  value = var.pilot_count
}`,note:'No providers or resources; validate in an isolated directory. Do not treat validation as deployment approval.'},
{title:'Prometheus — counter rate and target status',language:'PromQL',purpose:'Separate scrape availability from HTTP request rate.',code:`up{job="atlas-pilot"}
sum by (job) (rate(http_requests_total{job="atlas-pilot"}[5m]))`,note:'Run each expression separately on authorized metrics. A failed scrape is not proof a host is down.'},
{title:'CI — local preflight gate',language:'Shell',purpose:'Run validation before packaging; stop if tests fail.',code:`#!/usr/bin/env bash
set -eu
npm test
printf '%s\\n' 'Local tests passed; deployment still requires approval.'`,note:'For this project only; no automatic push or production deployment.'}
];
