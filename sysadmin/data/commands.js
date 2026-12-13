import {recoveryCommands} from '../src/resilience-engine.js';
import {opsCommands,opsErrors} from './ops-commands.js';
import {cloudCommands,cloudErrors} from './cloud-commands.js';
// Reference examples are for authorized systems only. Some are not implemented by the simulator.
const entries=`Get-CimInstance Win32_Processor|Hardware|Processor inventory|Read-only; reports CPU architecture and logical processor information.
Get-CimInstance Win32_OperatingSystem|Windows|OS inventory|Read-only; returns operating system properties.
Get-CimInstance Win32_ComputerSystem|Hardware|Computer inventory|Read-only; reports model and memory metadata.
Get-Process|Windows|Process inventory|Read-only; use CPU and working set properties with appropriate sampling.
Get-Counter|Windows|Performance metrics|Read-only; counter names may be localized.
Get-Volume|Storage|Volume inventory|Read-only; reports filesystem and free space.
Get-Disk|Storage|Disk inventory|Read-only; verify identity before any modifying command.
Get-PhysicalDisk|Storage|Physical disk health|Read-only; controller support varies.
Get-PnpDevice|Hardware|Plug and Play devices|Read-only; check device status and class.
Get-Tpm|Firmware|TPM status|Read-only; do not clear TPM during routine diagnostics.
Confirm-SecureBootUEFI|Firmware|Secure Boot state|Requires suitable firmware and permissions.
msinfo32|Hardware|System Information|GUI inventory including BIOS mode and Secure Boot state.
Get-Service|Windows|Service status|Read-only; check dependent services before changes.
Start-Service -Name DNS|Windows|Start DNS service|Changes service state; require authorized change and verify resolution.
Get-WindowsFeature|Windows Server|Server role inventory|Requires Server Manager module on supported systems.
Install-WindowsFeature -Name FS-FileServer|Windows Server|Install file server role|Changes server; review dependencies and restart requirements.
Get-ScheduledTask|Windows|Task inventory|Read-only; inspect principal, actions and triggers.
Get-WinEvent -LogName System -MaxEvents 30|Windows|Recent system events|Read-only; correlate provider and event ID.
Get-ItemProperty -Path HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion|Windows|Registry read|Read-only; exact path and architecture matter.
reg export HKLM\\SOFTWARE\\Example example.reg|Windows|Registry export example|Example key only; export before approved changes.
sfc /scannow|Recovery|Protected file verification and repair|Elevated; collect logs and check backup before repair.
DISM /Online /Cleanup-Image /ScanHealth|Recovery|Component store scan|Elevated; may take time.
Get-NetIPConfiguration|Networking|Interface settings|Read-only; inspect gateway and DNS.
Resolve-DnsName portal.atlas.test|Networking|DNS query|Synthetic reserved training name; not a public target.
Test-NetConnection -ComputerName server.example -Port 443|Networking|TCP reachability|Use authorized host; example name is reserved.
ipconfig /all|Networking|Adapter and DNS details|Read-only; output may expose internal network details.
Get-ADDomain|Identity|Domain metadata|Requires ActiveDirectory module and authorized domain access.
Get-ADForest|Identity|Forest metadata|Read-only; inspect domains and forest roles.
Get-ADDomainController -Filter *|Identity|Domain controller inventory|Read-only; evaluate sites and availability.
Get-ADUser -Identity alice|Identity|User inspection|Example identity; read-only.
Enable-ADAccount -Identity alice|Identity|Enable approved account|Changes access; verify approval and owner.
Get-ADGroupMember -Identity Helpdesk|Identity|Group membership|Read-only; nested membership needs additional review.
Add-ADGroupMember -Identity "App Readers" -Members alice|Identity|Grant group membership|Changes access; verify scope and approval.
Get-ADOrganizationalUnit -Filter *|Identity|OU inventory|Read-only; requires appropriate directory access.
New-ADOrganizationalUnit -Name Research|Identity|Create OU|Changes directory; explicitly select the intended parent in production.
Get-ADServiceAccount -Filter *|Identity|Managed service account inventory|Read-only; inspect authorized principals separately.
Get-GPO -All|Group Policy|Policy inventory|Requires GroupPolicy module.
gpresult /r|Group Policy|Resultant policy summary|Read-only; user and computer scope can differ.
gpupdate /force|Group Policy|Refresh policy|May require logoff or restart; use approved maintenance procedure.
repadmin /showrepl|Identity|Inbound replication status|Read-only; examine each naming context.
repadmin /replsummary|Identity|Replication summary|Read-only; investigate failures and delta.
dcdiag /test:DNS|Identity|DC DNS diagnostics|Use authorized domain controller; some tests can perform network operations.
w32tm /query /status|Identity|Time service status|Read-only; review source and offset.
w32tm /resync|Identity|Time synchronization|Changes system clock; check approved time source.
klist|Identity|Kerberos ticket cache|Read-only; protect identity-related output.
certutil -store My|PKI|Certificate store inventory|Read-only; inspect validity and key usage.
Get-MgUser -Top 10|Entra|Graph user inventory|Requires Graph module, authenticated tenant and appropriate scopes.
Get-MgAuditLogSignIn -Top 10|Entra|Sign-in log inspection|Requires suitable permissions and licensing.
Get-Help Get-Service -Examples|PowerShell|Command documentation|Read-only; local help may need updates.`;
const originalCommands=entries.split('\n').map((line,i)=>{const [syntax,area,title,note]=line.split('|');return {id:'cmd-'+(i+1),syntax,area,title,note}});
export const errors=[{code:'1722',title:'RPC server unavailable',note:'Check DNS, routing, firewall policy, service availability and replication partner health; verify with repadmin.'},{code:'0x80070005',title:'Access denied',note:'Identify the exact operation, principal and ACL or policy; do not grant broad privileges to bypass diagnosis.'},{code:'0x800f081f',title:'Component repair source not found',note:'Check image version and approved repair source; inspect DISM logs.'},{code:'KRB_AP_ERR_SKEW',title:'Kerberos time skew',note:'Verify client and DC clock synchronization and domain time hierarchy.'},{code:'DNS timeout',title:'DNS query failure',note:'Inspect resolver configuration, DNS service and network reachability.'},{code:'WHEA',title:'Hardware error reporting',note:'Review event details and firmware hardware logs, then use vendor diagnostics.'}];

const additional=`cat /etc/os-release|Linux|Identify distribution|Read-only; confirm support lifecycle separately.
uname -r|Linux|Kernel version|Read-only; installed kernels can differ from running kernel.
apt-cache policy|Linux|Package source policy|Read-only; inspect repository priority and candidate versions.
dnf check-update|Linux|Pending package updates|Exit code 100 indicates updates are available, not failure.
zypper lr -u|Linux|Repository inventory|Check URI and expected distribution before applying updates.
findmnt|Linux|Mount inventory|Compare target and backing device.
getfacl /srv/atlas|Linux|Inspect ACL|Requires path access; evaluate effective mask.
id alice|Linux|Identity and groups|Directory resolution may affect results.
visudo -c|Linux|Validate sudoers|Check syntax before changing access policy.
systemctl status nginx|Linux|Service status|Read-only; active does not prove application functionality.
journalctl -u nginx|Linux|Unit logs|Scope time range and avoid exposing sensitive entries.
sudo systemctl restart nginx|Linux|Restart approved service|Change action; confirm authorization and availability impact.
ps aux|Linux|Process inventory|May reveal sensitive command arguments.
ss -lnt|Linux|Listening TCP sockets|Read-only; process identity may require privilege.
sshd -t|Linux|Validate SSH daemon configuration|Keep console recovery available.
getenforce|Linux|SELinux enforcement state|Read-only; do not disable as routine repair.
ls -Z /srv/atlas|Linux|Inspect label|Requires SELinux support.
sudo restorecon -v /srv/atlas|Linux|Restore expected label|Review policy and target before modifying.
nft list ruleset|Linux|Firewall inventory|Requires appropriate privilege; protect rule details.
service nginx status|FreeBSD|Inspect service|Service must be installed and supported.
rcctl check sshd|OpenBSD|Inspect service|OpenBSD-specific syntax.
svcs -xv|Solaris|Service fault diagnosis|Review service dependencies.
lssrc -a|AIX|Subsystem inventory|AIX-specific command.
launchctl list|macOS|Launch jobs|Output depends on current bootstrap context.
diskutil list|macOS|Disk inventory|Read-only; distinguish physical and synthesized disks.
ip route|Network|IPv4 routes|Compare expected next hop and metric.
ip -6 route|Network|IPv6 routes|Check scope and router reachability.
ip neigh|Network|Neighbor cache|State alone does not establish end-to-end availability.
dig portal.atlas.test|DNS|DNS query|Synthetic name only; use approved lab resolver.
chronyc tracking|NTP|Clock state|Interpret offset and synchronization state.
show interfaces trunk|Switching|Trunk state|Cisco IOS-style syntax; platform dependent.
show spanning-tree|Switching|STP topology|Cisco IOS-style syntax; read-only.
show ip route|Routing|Route table|Cisco IOS-style syntax; verify return route.
lsblk -f|Storage|Filesystem inventory|Confirm serial and mount before changes.
blkid|Storage|Identify filesystem metadata|Privilege may affect results.
cat /proc/mdstat|Storage|Linux MD array status|Read-only; confirm member identities.
multipath -ll|Storage|Multipath state|Requires configured multipath tools.
pvs|Storage|Physical volume inventory|Read-only LVM reporting.
vgs|Storage|Volume group inventory|Read-only LVM reporting.
lvs|Storage|Logical volume inventory|Inspect thin-pool metadata as well as data.
smartctl -a /dev/sda|Storage|Drive telemetry|Confirm device mapping; privilege may be required.
quota -s|Storage|User quota|Filesystem and quota configuration dependent.
Get-VM|Hyper-V|VM inventory|Requires Hyper-V module and access.
Get-VMSnapshot -VMName LAB01|Hyper-V|Checkpoint inventory|Never delete differencing disks manually.
virsh list --all|KVM|Domain inventory|Connection URI and authorization matter.
virsh domstate lab01|KVM|Domain state|Read-only; inspect correct hypervisor.
virsh start lab01|KVM|Start approved VM|Check duplicate ownership and storage first.
pvesm status|Proxmox|Storage health|Read-only; check free space and enabled state.
pvecm status|Proxmox|Cluster quorum|Review voting and membership; do not force quorum casually.`;
export const commands=[...originalCommands,...cloudCommands,...opsCommands,...additional.split('\n').map((line,i)=>{const [syntax,area,title,note]=line.split('|');return {id:'cmd-v40-'+(i+1),syntax,area,title,note}})];
errors.push({code:'ENOSPC',title:'No space left on device',note:'Check blocks, inode capacity, quotas and thin-pool space. Reclaim only approved data.'},{code:'EACCES',title:'Permission denied',note:'Check effective identity, ancestor directory traversal, ACL mask and mandatory access policy.'},{code:'NXDOMAIN',title:'DNS name does not exist',note:'Check query spelling, authoritative zone, split DNS and cache lifetime.'},{code:'No route to host',title:'Reachability failure',note:'Check routes, neighbor state, gateway, firewall and return path.'},{code:'Degraded MD array',title:'RAID redundancy loss',note:'Identify failed member by serial, check backup and remaining members before approved rebuild.'},{code:'VM admission failure',title:'Insufficient failover capacity',note:'Check reservations, placement constraints, host capacity and storage health.'});

errors.push(...cloudErrors);

errors.push(...opsErrors);

commands.push(...recoveryCommands);
errors.push(...[
['Backup chain incomplete','Missing dependent restore point','Inspect the full/incremental sequence and recovery catalog; preserve all copies and select a verified alternate restore point.'],
['Recovery media not verified','Untrusted or unavailable system image','Check trusted image provenance, keys, format and recovery target isolation before restoration.'],
['Quorum lost','Cluster majority unavailable','Inspect node and witness state; never force competing storage writers without verified fencing and authorization.'],
['RTO/RPO violation','Recovery objective missed','Compare measured elapsed recovery time and last usable data checkpoint independently; record corrective actions.'],
['Uncontained recovery source','Reconstruction blocked','Preserve evidence, contain the source and validate clean media and credential rotation before any reconnection.'],
['Unassigned P1','Incident ownership missing','Acknowledge using the local priority matrix, identify accountable owner and record communications and escalation.'],
['CMDB identity mismatch','Conflicting asset identifier','Reconcile authoritative identity and service relationships under approved change controls; preserve previous record.'],
['Single-feed overload','Redundancy power headroom inadequate','Use qualified facilities review; compare full failover load with the weaker feed planning limit.'],
['GPU placement rejected','Requested accelerator unavailable','Inspect scheduler events, available GPU memory and driver compatibility; use approved resource placement.'],
['Migration lag exceeds target','Cutover not ready','Check replication progress and owner approval; hold cutover until consistency and rollback conditions are met.'],
['Regional failover blocked','Unverified shared dependency','Verify source fencing, replica readiness, identity and network recovery before traffic activation.'],
['High p95 and database wait','Downstream latency bottleneck','Correlate traces with database wait and baseline; apply reviewed correction only and validate under representative load.'],
['Runbook missing rollback','Operational procedure incomplete','Require rollback checkpoint, owner, scope and validation before exercise.'],
['Handoff not acknowledged','Unclear incident ownership','Transfer timeline, evidence, next action and risk to receiving operator; escalate when unacknowledged.'],
['Capstone acceptance incomplete','Missing recovery evidence','Document scope, test outcome, security controls and residual risk; do not claim production qualification.']
].map(([code,title,note])=>({code,title,note})));
