// Reference only unless explicitly exposed by the simulator. Authorized administration only.
const rows=`Get-MgOrganization|Microsoft 365|Tenant inventory|Requires appropriate Microsoft Graph permissions and connected tenant.
Get-MgSubscribedSku|Microsoft 365|License inventory|Review consumed and enabled units; do not infer assignment from SKU alone.
Get-MgUserLicenseDetail -UserId user-id|Microsoft 365|User license details|Replace user-id with approved identity.
Get-MessageTraceV2|Exchange Online|Message trace|Use supported Exchange Online module and scoped time filters.
Get-Queue|Exchange Server|Transport queue|On-premises Exchange shell; inspect status and next hop.
Get-ReceiveConnector|Exchange Server|Receive connector inventory|Review bindings, permissions and scoped remote addresses.
Get-DkimSigningConfig|Exchange Online|DKIM configuration|Review enabled state and selector DNS records.
Get-SPOSite|SharePoint Online|Site inventory|Requires SharePoint admin connection and scope.
Get-SPOExternalUser|SharePoint Online|External users|Check guest lifecycle and sharing scope.
Get-CsTeamsMeetingPolicy|Teams|Meeting policies|Inspect policy assignments as well as policy definitions.
Get-MgDeviceManagementManagedDevice|Intune|Managed device inventory|Requires approved DeviceManagement permissions; filter or page results.
Get-MgDeviceManagementDeviceCompliancePolicy|Intune|Compliance policies|Inspect assignments and platform-specific settings.
Get-HotFix|Windows|Installed hotfix inventory|Not a complete inventory of every installed update type.
Get-AuthenticodeSignature -FilePath .\\package.ps1|PowerShell|Signature status|Check trusted publisher and approved hash separately.
Get-Printer|Windows|Printer inventory|Review driver and port configuration.
Get-NetFirewallProfile|Windows|Firewall profile state|Inspect active profiles and policy sources.
Get-NetFirewallRule -Enabled True|Windows|Enabled firewall rules|Also inspect associated address and port filters.
Get-MpPreference|Defender|Antivirus and ASR preferences|Compare effective policy with approved baseline.
Get-MpComputerStatus|Defender|Protection health|Review sensor and protection state; not proof of end-to-end telemetry.
auditpol /get /category:*|Windows|Audit policy|Read-only; verify effective audit subcategories.
ss -lntup|Linux|Listening sockets|Process details may need authorized elevation.
Get-BitLockerVolume|BitLocker|Encryption status|Do not export recovery passwords into logs.
cryptsetup status atlas-data|LUKS|Mapped device status|Use an approved mapping name.
openssl x509 -in cert.pem -noout -dates -subject -issuer|PKI|Certificate metadata|Inspect local public certificate, not private key.
Get-WinEvent -LogName System -MaxEvents 20|Windows|Recent system events|Restrict output and protect sensitive data.
wevtutil gl System|Windows|Event channel configuration|Read-only channel metadata.
suricata -T -c /etc/suricata/suricata.yaml|Suricata|Configuration test|Use approved config and installed version; no traffic replay.
snmpget -v3 -l authPriv -u monitor router.example.test sysUpTime.0|SNMP|Authorized uptime query|Configure credentials through approved secure mechanisms; illustrative host.
promtool check config prometheus.yml|Prometheus|Configuration validation|Check rule files separately.
promtool check rules alerts.yml|Prometheus|Rule validation|Use fixture tests for behavior, not syntax alone.
amtool check-config alertmanager.yml|Alertmanager|Route configuration validation|Verify delivery in a test environment.
up|PromQL|Target scrape status|A value of zero indicates a failed scrape, not necessarily host failure.
rate(http_requests_total[5m])|PromQL|Counter rate|Apply only to suitable counters and select meaningful labels.
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))|PromQL|Classic histogram p95|Requires compatible bucket boundaries and adequate samples.
wecutil es|Windows Event Collector|List subscriptions|Inspect subscription status and source authorization.
logger -t atlas-training synthetic-check|Linux|Benign local test event|Only authorized environment; no sensitive content.
Get-Command -Module Microsoft.PowerShell.Management|PowerShell|Command discovery|Check module version and help before production use.
Get-Service | Where-Object {$_.Status -eq 'Running'}|PowerShell|Object filtering|Read-only example; pipeline receives objects.
bash -n script.sh|Bash|Syntax check|Does not execute script or validate runtime behavior.
python -m unittest discover|Python|Run unit tests|Execute only trusted tests in isolated development environment.
ansible-inventory --graph|Ansible|Inventory scope|Review groups before applying a playbook.
ansible-playbook site.yml --syntax-check|Ansible|Playbook syntax|Does not prove safety or idempotence.
ansible-playbook site.yml --check --limit pilot|Ansible|Pilot check mode|Some modules do not support check mode; inspect output for secrets.
terraform validate|Terraform|Configuration validation|Initialize trusted providers first; not a live plan.
terraform plan -out=reviewed.tfplan|Terraform|Create reviewable plan|Plan files may contain secrets; protect and revalidate before apply.
tofu validate|OpenTofu|Configuration validation|Use pinned dependencies.
puppet parser validate site.pp|Puppet|Manifest syntax|Use matching Puppet version and test catalog behavior.
git diff --check|Git|Whitespace validation|Does not substitute for review or tests.
git log --oneline -10|Git|Recent history|Read-only repository evidence.
git status --short|Git|Working tree changes|Review unintended changes before staging.`;
// Some commands contain a pipe in their syntax; encode the one pipeline row separately.
export const opsCommands=rows.split('\n').map((line,i)=>{const p=line.split('|');const note=p.pop(),title=p.pop(),area=p.pop(),syntax=p.join('|');return {id:'cmd-v80-'+(i+1),syntax,area,title,note}});
export const opsErrors=[['AADSTS53003','Conditional Access blocked sign-in','Review sign-in logs, policy evaluation and device compliance; preserve emergency access.'],['License assignment error','Missing entitlement or assignment conflict','Check seats, usage location, group processing and conflicting service plans.'],['SMTP 4xx','Temporary mail delivery failure','Review exact enhanced status, queue and transport evidence; avoid weakening relay restrictions.'],['SMTP 5xx','Permanent mail rejection','Review recipient, policy, sender authentication and exact rejection response.'],['Intune noncompliant','Device policy not satisfied','Inspect per-setting results, last sync, assignment and grace period.'],['0x800f081f','Windows servicing source missing','Check servicing logs and supported source matching installed edition and build.'],['Certificate expired','TLS validity failure','Verify endpoint chain, clock and SAN; renew through approved CA.'],['Sensor inactive','Endpoint telemetry absent','Check onboarding, agent status, approved transport and last heartbeat.'],['Target down','Prometheus scrape failure','Check target URL, TLS, authentication, reachability and scrape error.'],['High cardinality','Excessive metric series','Review label combinations and bound high-cardinality dimensions.'],['Parser failure','Log normalization failure','Preserve raw events, test parser against representative samples and reprocess authorized records.'],['State lock held','IaC state in use','Identify owner and active run; never force unlock without verified ownership and approval.'],['Pipeline gate failed','Deployment not authorized','Inspect failing validation or approval; do not bypass protected environment gates.']].map(([code,title,note])=>({code,title,note}));
