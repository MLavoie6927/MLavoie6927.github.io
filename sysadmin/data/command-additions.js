// Milestone 101.0: curated exact examples, including read-only alternatives for GUI-driven workflows.
// Columns: module numbers | exact syntax | purpose | safety / prerequisites.
const real=`6|lscpu|Display CPU architecture, cores, threads and NUMA topology.|Linux util-linux; read-only.
6,14|Get-Counter -Counter '\\Processor(_Total)\\% Processor Time'|Sample total processor utilization.|Windows performance counter names are localized; sample over time.
7|free -h|Display RAM and swap usage in human-readable units.|Linux; available memory is generally more useful than free memory alone.
7|vmstat 1 5|Sample runnable tasks, memory, swap, I/O and CPU five times.|Linux procps; first report is generally since boot.
8|lspci -nn|List PCI devices with numeric vendor and device IDs.|Linux pciutils; read-only.
8,89|nvidia-smi|Display NVIDIA GPU inventory, driver version, memory and utilization.|Requires supported NVIDIA hardware and driver; no changes.
9|efibootmgr -v|List UEFI boot entries and device paths.|Linux UEFI host; appropriate permissions; do not add or delete entries during diagnosis.
10|ps -eo pid,ppid,stat,comm|List process IDs, parent IDs, state and executable names.|Linux procps; read-only.
10|lsmod|List loaded Linux kernel modules.|Read-only; a loaded module is not evidence that a device works.
11|whoami /all|Display Windows current token, groups and privileges.|Read-only; output contains identity information.
11|Get-LocalUser|List local Windows user accounts.|Microsoft.PowerShell.LocalAccounts module; not domain accounts.
12|Get-WindowsFeature -Name DNS|Check DNS Server role installation state.|Windows Server ServerManager module.
13|Get-CimInstance Win32_Service|Read service configuration and state.|Windows CIM; inspect start mode and account without modifying them.
14|Get-Process | List Windows processes.|See existing Get-Process entry for details.
15|reagentc /info|Display Windows Recovery Environment status and configuration.|Elevated Windows console may be required; do not disable recovery.
16|Get-ADReplicationSite -Filter *|List Active Directory replication sites.|ActiveDirectory module and directory access.
17|Get-ADServiceAccount -Filter *|List managed service accounts.|ActiveDirectory module; audit scope and permissions.
18|Get-GPResultantSetOfPolicy -ReportType Html -Path .\\rsop.html|Generate an RSoP report for the selected context.|GroupPolicy module; writes local report; safeguard policy data.
19|setspn -L LAB-SVC|List service principal names registered to the example account.|AD access required; listing does not modify SPNs.
20|Get-MgIdentityConditionalAccessPolicy|List Conditional Access policies.|Microsoft Graph PowerShell; authorized policy read permissions and licensing.
21|rpm -q kernel|Query installed RPM kernel packages.|RPM-based systems; read-only.
21|apt list --installed|List installed APT packages.|Debian-family systems; apt output is not a stable scripting interface.
22|stat /srv/atlas|Display file metadata and permission bits.|Linux; inspect ACLs separately.
22|namei -l /srv/atlas|Show permissions for each component of a path.|Linux util-linux; use to diagnose traversal permissions.
23|systemctl list-timers --all|List active and inactive systemd timers.|Systemd host; read-only.
23|systemd-cgtop|Display resource usage by control group.|Systemd; data depends on enabled controllers.
24|aa-status|Display AppArmor profiles and enforcement status.|AppArmor system; appropriate permissions.
25|sw_vers|Display macOS product name and version.|macOS; read-only.
26|ip -br address|Display concise interface addresses and link state.|Linux iproute2.
26|ping -c 4 192.0.2.1|Send four ICMP echo requests to an example address.|Documentation address; replace only with authorized reachable host; ICMP may be filtered.
27|Get-DhcpServerv4Scope|List IPv4 DHCP server scopes.|Windows DHCP module; approved DHCP server access.
27|Get-DnsServerZone|List DNS server zones.|Windows DNS Server module; approved server access.
28|show vlan brief|List VLANs and associated access ports.|Cisco IOS-style privileged EXEC; platform dependent.
29|Get-NetIPsecRule|List Windows IPsec policy rules.|NetSecurity module; effective policy may differ by policy store.
30|curl -I https://portal.atlas.test|Request HTTP response headers from the example HTTPS service.|Use authorized resolvable lab hostname; verify TLS normally; HTTP HEAD may differ from GET.
31|lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS|List block devices, sizes, filesystem types and mount points.|Linux util-linux; available columns depend on version.
32|mdadm --detail /dev/md0|Inspect array state, layout and members.|Linux MD tools; verify exact array; no assembly or repair.
33|iscsiadm -m session|Display established iSCSI sessions.|Linux open-iscsi; approved host access.
34|zpool status|Show ZFS pool health and device errors.|OpenZFS or supported ZFS system; read-only.
34|zfs list|List ZFS datasets and space accounting.|ZFS; read-only.
35|iostat -xz 1 5|Sample extended block-device utilization and latency.|Linux sysstat; first sample may be since boot.
36|esxcli network nic list|List ESXi physical NICs and link status.|Authorized ESXi administration shell; read-only.
36|Get-VMHost|List connected vSphere hosts.|VMware PowerCLI; authenticated vCenter or ESXi connection.
37|Get-VMSwitch|List Hyper-V virtual switches.|Hyper-V module; authorized host access.
38|qm list|List QEMU virtual machines on a Proxmox node.|Proxmox VE; read-only.
39|Get-ClusterNode|List Windows Failover Cluster nodes and state.|FailoverClusters module; appropriate cluster permissions.
40|Get-VMHostNumaNode|Display Hyper-V host NUMA topology.|Hyper-V PowerShell module; read-only.
41|aws sts get-caller-identity|Return current AWS principal, account and ARN.|AWS CLI credentials; confirm intended account; protect output.
42|az account show|Show active Azure subscription and tenant context.|Azure CLI login required; protect identifiers.
43|gcloud config list|Show active Google Cloud CLI configuration.|Check project and account before querying cloud resources.
44|ip route get 192.0.2.20|Show selected Linux route for an example destination.|Local routing lookup; documentation address; no packet sent.
45|aws ce get-cost-and-usage --time-period Start=2026-11-01,End=2026-12-01 --granularity MONTHLY --metrics UnblendedCost|Query example monthly AWS unblended cost.|Cost Explorer enabled and authorized; API can incur charges; end date exclusive.
46|docker stats --no-stream|Display one sample of container resource usage.|Docker daemon access is privileged; read-only request.
47|kubectl cluster-info|Display Kubernetes control-plane and core service addresses.|Use authorized kubeconfig and correct context.
48|kubectl get events -n atlas --sort-by=.metadata.creationTimestamp|List namespace events in creation-time order.|Events are short-lived; protect cluster metadata.
49|helm history atlas-web -n atlas|List Helm release revisions.|Authorized namespace access; does not roll back.
50|kubectl top nodes|Display node CPU and memory usage.|Requires Metrics API; does not show all capacity constraints.
51|Get-Website|List IIS sites and state.|WebAdministration module; authorized IIS host.
52|nginx -V|Display NGINX build options and version.|Output is commonly on stderr; read-only.
53|curl -I https://example.com|Request HTTP headers for an example HTTPS URL.|External request; use authorized test endpoint for operations.
54|java -version|Display Java runtime version.|Often writes to stderr; verify application runtime separately.
55|rabbitmqctl list_connections name state|List RabbitMQ connections and their state.|Authorized broker node access; protect connection metadata.
56|SELECT name, enabled FROM msdb.dbo.sysjobs|List SQL Server Agent jobs and enabled state.|Run in authorized SQL session; metadata visibility depends on permissions.
57|SELECT pg_last_xact_replay_timestamp();|Return timestamp of last replayed transaction on PostgreSQL standby.|NULL or idle intervals may not indicate current replication lag.
58|redis-cli INFO replication|Report Redis replication roles and link state.|Authorized Redis connection; never expose credentials on command line.
59|SELECT * FROM pg_stat_activity;|Display PostgreSQL backend activity.|Query text may contain secrets; use scoped access and redact outputs.
60|pg_restore --list backup.dump|List archive contents without restoring.|PostgreSQL archive formats only; authorized backup file.
61|Get-MgContext|Show current Microsoft Graph PowerShell context.|Check tenant and granted scopes; does not grant access.
62|Get-TransportRule|List Exchange mail flow rules.|Exchange PowerShell permissions; protect rule contents.
63|Get-SPOTenant|Read SharePoint Online tenant properties.|Authorized SharePoint Online admin connection.
64|dsregcmd /status|Display Windows device join and registration information.|Run in relevant user context; redact tenant and device identifiers.
65|winget list|List installed applications known to Windows Package Manager.|May query configured sources; version and policy dependent.
66|Get-NetFirewallProfile|Display Windows firewall profiles and settings.|Read-only; see existing reference.
67|rpm -q openssl|Check installed OpenSSL RPM package version.|Version alone is not proof of vulnerability because vendors backport fixes.
68|openssl version -a|Display OpenSSL version and build configuration.|Read-only; does not expose key contents.
69|Get-WinEvent -LogName Microsoft-Windows-Windows Defender/Operational -MaxEvents 10|Read recent Defender operational events.|Quote log name when it contains spaces; use corrected quoted example below.
70|Get-MgRoleManagementDirectoryRoleAssignment|List Entra directory role assignments.|Authorized Graph directory role management read permissions.
71|systemctl --failed|List failed systemd units.|Read-only; confirm user impact independently.
72|promtool check rules alerts.yml|Validate Prometheus rule file.|Local fixture; existing reference.
73|journalctl --disk-usage|Display disk space consumed by journal files.|Read-only; not a retention policy check by itself.
74|otelcol validate --config=collector.yaml|Validate Collector configuration without starting pipelines.|Check installed distribution/version for validate support; local config.
75|curl -I http://localhost|Request local HTTP headers to verify response.|Authorized local service; no external request.
76|Get-Help Get-Service -Full|Display full PowerShell help for Get-Service.|Help availability depends on installed help; read-only.
77|shellcheck script.sh|Perform static linting of a Bash script.|Requires ShellCheck; does not execute the script.
78|ansible-config dump --only-changed|Show non-default Ansible configuration.|Protect paths and sensitive values; read-only.
79|terraform show -no-color reviewed.tfplan|Display a saved Terraform plan for review.|Plan can contain sensitive values; secure file and output.
80|git rev-parse HEAD|Print current Git commit hash.|Local repository; useful for artifact provenance.
81|restic snapshots|List backup snapshots in an authorized repository.|Repository access required; read-only listing.
82|wbadmin get versions|List available Windows Backup recovery versions.|Elevated access and configured backup target may be needed.
82|borg list /backup/repository|List archives in a Borg 1.x repository.|Borg 1.x syntax; authorized repository; Borg 2 uses different syntax.
83|Get-ClusterQuorum|Display Windows Failover Cluster quorum configuration.|FailoverClusters module; does not change quorum.
83|pcs status|Display Pacemaker cluster and resource status.|Authorized Linux cluster; do not force failover from this inventory.
84|date -u +%FT%TZ|Print UTC timestamp for recovery evidence.|GNU/BSD date supports this format; compare synchronized clocks.
85|sha256sum image.iso|Compute SHA-256 digest of a local recovery image.|Compare with a trusted expected digest or signature; hash alone does not establish provenance.
86|Get-Date -Format o|Emit ISO 8601 timestamp for an incident record.|PowerShell; record time zone and synchronization status.
87|Get-CimInstance Win32_BIOS|Inventory BIOS version and system serial metadata.|Windows CIM; restrict asset identifiers.
88|ipmitool sensor list|List available BMC sensor readings.|Authorized local BMC interface; avoid sharing credentials or operating power controls.
89|sinfo|Display Slurm partitions and node states.|Authorized Slurm cluster access; read-only.
89|DSPJOB|Display IBM i job information.|IBM i CL; interactive display; use authorized job context.
90|rsync -avn /source/ /destination/|Preview an archive-mode migration without transferring files.|Dry run only; check trailing slashes and destination scope; no delete option.
91|traceroute 192.0.2.20|Trace network hops toward an example destination.|Authorized diagnostics only; responses may be filtered.
92|uptime|Display uptime and load averages.|Unix-like systems; load is not a direct CPU utilization percentage.
93|git diff --check|Check Git changes for whitespace errors.|Existing Git reference; not a functional test.
94|journalctl --since today -p err|List error-priority journal entries since local midnight.|Linux systemd; redact sensitive logs and correlate UTC timestamps.
95|git status --short|Display compact working-tree status for evidence review.|Existing reference; not proof of successful tests.`;
// Remove deliberately superseded examples and retain exact quoted syntax.
const ignored=new Set(['Get-Process ','Get-ADServiceAccount -Filter *','Get-NetFirewallProfile','promtool check rules alerts.yml','git diff --check','git status --short','Get-WinEvent -LogName Microsoft-Windows-Windows Defender/Operational -MaxEvents 10']);
export const additionalCommands=real.split('\n').map(row=>row.split('|')).filter(([m,syntax])=>!ignored.has(syntax)).map(([m,syntax,title,note])=>({modules:m.split(',').map(Number),syntax,title,note,area:'Module reference'}));
additionalCommands.push({modules:[69],syntax:'Get-WinEvent -LogName "Microsoft-Windows-Windows Defender/Operational" -MaxEvents 10',title:'Read recent Defender operational events.',note:'Windows Event Log access required; redact sensitive evidence.',area:'Windows'});
// Exact commands in the shipped automation examples, rather than pretending language keywords are shell commands.
export const scriptCommands=[
[76,'Select-Object Name, Status, DisplayName','Select named properties from pipeline objects.','PowerShell; read-only transformation.'],[76,'ConvertTo-Json -Depth 3','Serialize pipeline objects as JSON up to the specified depth.','PowerShell; redact sensitive properties before export.'],[76,'Write-Error $_','Emit an error record for the current pipeline or caught error object.','PowerShell; error action preferences affect behavior.'],[76,'Get-Service -Name $Name','Query the service named in a PowerShell variable.','Requires a defined variable; example script validates the name.'],[76,'Select-Object Name, Status','Select service name and state fields.','PowerShell pipeline; no state change.'],[76, 'exit 1','Exit the current script or shell with a nonzero status.','PowerShell or Bash; running interactively can close the session.'],[77,'#!/usr/bin/env bash','Select Bash as the script interpreter via env.','Shebang directive, not a terminal command to execute directly.'],[77,'set -u','Treat expansion of unset variables as an error.','Bash; test script behavior before use.'],[77,'df -P','Report filesystem capacity with portable output columns.','Unix-like systems; read-only.'],[77,"printf '%s\\n' 'Filesystem inventory failed' >&2",'Print a diagnostic message to standard error.','Bash; redirection writes to stderr, not a file.'],[78,'ansible.builtin.service_facts','Gather installed service facts from target hosts.','Ansible module, not a standalone shell command.'],[78,'ansible.builtin.debug','Emit an Ansible diagnostic message.','Ansible module; avoid logging secrets.']
].map(([m,syntax,title,note])=>({modules:[m],syntax,title,note,area:'Automation example'}));
scriptCommands.push(...[
[72,'up{job="atlas-pilot"}','Select scrape success samples for the atlas-pilot job.','PromQL expression; run in an authorized Prometheus query interface.'],
[72,'sum by (job) (rate(http_requests_total{job="atlas-pilot"}[5m]))','Estimate per-second HTTP request rate over five minutes, grouped by job.','PromQL; assumes a counter metric and sufficient samples.'],
[80,'set -eu','Enable Bash errexit and unset-variable checking.','Errexit has conditional exceptions; test failure behavior explicitly.'],
[80,'npm test','Execute the test script declared in the current package.json.','Run only trusted project scripts in an isolated local development environment.'],
[80,"printf '%s\\n' 'Local tests passed; deployment still requires approval.'",'Print the local test completion message.','Bash; does not authorize or perform deployment.'],
[77,'json.loads(raw)','Parse serialized JSON into Python objects.','Python API, not shell syntax; reject invalid input and bound input size.'],
[77,"Path('fixture.json').open('rb')",'Open a local fixture in binary read mode.','Python API; use a trusted local path.'],
[77,'f.read(65537)','Read at most 65,537 bytes from the open fixture.','Python API; the example rejects input over 65,536 bytes.'],
[77,'len(raw)','Return the size of the bytes object.','Python built-in; used for the input limit.'],
[77,'isinstance(data, dict)','Check whether the parsed value is a dictionary.','Python built-in; validation is not execution.'],
[77,"isinstance(data.get('healthy'), bool)",'Check that the healthy property is a Boolean.','Python expression; assumes data is already a dictionary.'],
[77,"print('Fixture valid')",'Print successful fixture validation.','Python built-in; no system changes.'],
[79,'floor(var.pilot_count)','Round the numeric Terraform expression down to an integer.','HCL expression; used with equality to validate integer-valued inputs.']
].map(([m,syntax,title,note])=>({modules:[m],syntax,title,note,area:'Automation example'})));
additionalCommands.push(...[
[15,76,'Get-Help','Display help for PowerShell commands; without arguments, display general help.','PowerShell help content depends on installed help.'],[15,76,'Get-Command','Discover available cmdlets, functions, aliases and applications.','Read-only PowerShell command discovery.'],[15,76,"Where-Object {$_.Status -eq 'Running'}",'Filter pipeline objects to those with Running status.','PowerShell filter; expects objects with a Status property.'],[15,76,'Select-Object','Select objects or specified properties from pipeline input.','PowerShell; pass properties or selection options to suit the task.'],[21,'apt list --upgradable','List packages with available upgrades in the local APT metadata.','Metadata may be stale; no package installation.'],[22,35,'df -h','Display filesystem usage and available space.','Linux and many UNIX systems; output units may vary.'],[22,35,'du -sh /srv/atlas','Summarize disk usage of the example directory.','Read-only traversal; can be expensive and excludes inaccessible data.'],[23,'sudo systemctl daemon-reload','Reload systemd unit files and rebuild the dependency graph.','Elevated operation; does not itself restart services. Use after reviewed unit changes.'],[35,'nvme smart-log /dev/nvme0','Read SMART / health information from an NVMe controller.','Linux nvme-cli; confirm correct device and permissions.'],[38,'virsh dominfo lab01','Display domain state and configuration summary.','Authorized libvirt connection; example VM name.'],[38,'virsh net-list --all','List active and inactive virtual networks.','Authorized libvirt connection; no changes.'],[78,'ansible-playbook site.yml --check --diff --limit pilot','Preview supported changes and diffs on the pilot inventory group.','Check mode is not a complete safety guarantee; diffs may expose secrets.']
].map(([...r])=>{const note=r.pop(),title=r.pop(),syntax=r.pop();return {modules:r,syntax,title,note,area:'Module reference'}}));
