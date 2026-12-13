// v122: focused, manually authored diagnostic references for cross-platform enterprise operations.
// Each example is a reference, not a live command executed by the website.
const groups=[
['Windows PowerShell',[11,13,14,76],'https://learn.microsoft.com/powershell/module/microsoft.powershell.management/',[
['Get-Process | Sort-Object CPU -Descending | Select-Object -First 10','Rank processes by accumulated CPU seconds; this is not instantaneous CPU utilization.'],
['Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3"','List fixed logical disks with Size and FreeSpace in bytes.'],
['Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory','Return installed physical memory reported by CIM in bytes.'],
['Get-WinEvent -FilterHashtable @{LogName="System";Level=2} -MaxEvents 20','Retrieve up to twenty System log error events.'],
['Get-Service | Where-Object Status -eq Running','Filter the service inventory to services in the Running state.'],
['Get-ChildItem C:\\Windows\\Logs -File -Recurse | Sort-Object Length -Descending | Select-Object -First 10','Identify the largest visible files under the Windows Logs directory.'],
['Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 10','Rank processes by working-set memory; shared pages may be counted in more than one process.'],
['Get-CimInstance Win32_OperatingSystem | Select-Object LastBootUpTime','Inspect the last recorded operating-system boot time.']]],
['Active Directory',[16,17,19],'https://learn.microsoft.com/powershell/module/activedirectory/',[
['Get-ADDomain | Select-Object PDCEmulator,RIDMaster,InfrastructureMaster','Inspect the three domain-level FSMO role owners.'],
['Get-ADForest | Select-Object SchemaMaster,DomainNamingMaster','Inspect the two forest-level FSMO role owners.'],
['Get-ADDomainController -Filter * | Select-Object HostName,Site,IsGlobalCatalog','Inventory domain controllers, their sites and global catalog status.'],
['Get-ADReplicationFailure -Target atlas.test -Scope Domain','Query recorded AD replication failures across the example domain.'],
['Get-ADDefaultDomainPasswordPolicy','Read the default domain password and lockout policy.'],
['Get-ADFineGrainedPasswordPolicy -Filter *','Enumerate fine-grained password settings objects.'],
['Get-ADTrust -Filter *','Enumerate directory trust objects visible in the current domain.']]],
['Linux diagnostics',[21,22,23,24],'https://man7.org/linux/man-pages/',[
['ps -eo pid,comm,pcpu,pmem --sort=-pcpu','Display process identifiers, commands and utilization ordered by CPU percentage.'],
['ps -eo pid,comm,rss --sort=-rss','Rank processes by resident memory in KiB on procps implementations.'],
['journalctl -b -p err --no-pager','Display error-or-higher-priority journal records from the current boot.'],
['journalctl --disk-usage','Report disk space occupied by journal files.'],
['systemctl list-units --state=failed','List loaded systemd units currently in a failed state.'],
['systemctl show nginx -p ActiveState -p SubState -p Result','Inspect machine-readable unit state and the most recent recorded service result.'],
['findmnt --verify --verbose','Validate mount table configuration and report detected issues.'],
['lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS','List block device hierarchy, sizes, filesystems and mount points.'],
['ss -lntp','List listening TCP sockets numerically with process information where permitted.'],
['ip -s link show','Inspect interface counters including packet drops and errors.'],
['df -i -h','Check inode availability; inode exhaustion can prevent file creation even with free blocks.'],
['du -x -h --max-depth=1 /var','Estimate directory usage below /var without crossing filesystem boundaries.']]],
['Kubernetes',[47,48,50],'https://kubernetes.io/docs/reference/kubectl/',[
['kubectl get pods -A --field-selector=status.phase=Failed','Find pods whose phase is Failed across visible namespaces.'],
['kubectl get events -A --sort-by=.metadata.creationTimestamp','List visible events in creation-time order. Events have limited retention.'],
['kubectl get deployment -n atlas -o wide','Inspect deployment readiness and image information for the atlas namespace.'],
['kubectl get endpointslices -n atlas -o wide','Inspect service endpoint slices, including addresses and port information.'],
['kubectl auth can-i get secrets -n atlas','Check whether the current identity is authorized to get Secret resources; does not retrieve Secret data.'],
['kubectl rollout history deployment/web -n atlas','Inspect recorded revisions for the example web deployment.'],
['kubectl get resourcequota,limitrange -n atlas','Inspect namespace resource quotas and default/maximum resource constraints.'],
['kubectl get nodes -o custom-columns=NAME:.metadata.name,KUBELET:.status.nodeInfo.kubeletVersion','List node names and kubelet versions for upgrade planning.']]],
['Azure CLI',[42,45],'https://learn.microsoft.com/cli/azure/',[
['az account list --query "[].{Name:name,State:state,Default:isDefault}" -o table','List visible Azure subscriptions and their state/default selection.'],
['az vm list -d --query "[].{Name:name,Power:powerState,ResourceGroup:resourceGroup}" -o table','Inventory visible VMs and power states; detailed listing can take additional API calls.'],
['az network nsg rule list --resource-group atlas-rg --nsg-name atlas-nsg -o table','Inspect configured rules for the example network security group.'],
['az monitor activity-log list --offset 1h --max-events 20','Retrieve up to twenty Azure Activity Log records from the last hour.'],
['az resource list --resource-group atlas-rg --query "[].{Name:name,Type:type,Location:location}" -o table','Inventory resource types and regions in the example resource group.']]],
['Google Cloud CLI',[43,45],'https://cloud.google.com/sdk/gcloud/reference',[
['gcloud compute instances list --format="table(name,zone,status)"','List Compute Engine VM names, zones and status in the active project.'],
['gcloud compute disks list --format="table(name,zone,sizeGb,status)"','Inspect persistent disk sizes and state in the active project.'],
['gcloud compute networks subnets list --format="table(name,region,ipCidrRange)"','Inventory subnets with their regions and primary CIDR ranges.'],
['gcloud container clusters list --format="table(name,location,status)"','List visible GKE cluster names, locations and status.'],
['gcloud projects describe atlas-example --format="value(projectNumber)"','Return the numeric project identifier for the example project if authorized.']]],
['PostgreSQL',[57,59,60],'https://www.postgresql.org/docs/current/monitoring-stats.html',[
['SELECT datname, numbackends, xact_commit, xact_rollback FROM pg_stat_database;','Inspect database connection counts and cumulative commit/rollback counters.'],
['SELECT pid, state, wait_event_type, wait_event FROM pg_stat_activity;','Inspect session state and wait events, subject to role visibility.'],
['SELECT schemaname, relname, n_live_tup, n_dead_tup FROM pg_stat_user_tables;','Inspect estimated live/dead tuple counts for user tables; estimates are not exact counts.'],
['SELECT pg_is_in_recovery();','Determine whether this PostgreSQL instance is in recovery.'],
['SELECT slot_name, slot_type, active FROM pg_replication_slots;','Inspect replication slot type and active status without changing slots.']]],
['Git operations',[80,87,90],'https://git-scm.com/docs',[
['git diff --check','Detect whitespace errors and conflict markers introduced by unstaged changes.'],
['git diff --cached --check','Check staged changes for whitespace errors and conflict markers.'],
['git status --short --branch','Display branch information and compact working tree status.'],
['git log -10 --oneline --decorate','Show ten recent commits with abbreviated hashes and ref decorations.'],
['git ls-files --stage','List tracked index entries with modes, object IDs and stage numbers.'],
['git show --stat HEAD','Display the current commit summary and file change statistics.']]]
];
export const operationsExamples=groups.flatMap(([area,modules,source,rows])=>rows.map(([syntax,title])=>({syntax,title,area,modules,source,kind:syntax.startsWith('SELECT ')?'expression':'reference only',note:'Diagnostic reference only. Run only against an authorized environment; confirm product version, example names, access scope and output sensitivity. No host or cloud execution occurs here.',family:syntax.split(/\s+/)[0],origin:'Curated example',version:'Platform/version dependent; verify locally'})));
