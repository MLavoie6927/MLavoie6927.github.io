// Local, deterministic extension. All Lab commands are deliberately fictional.
// Each scenario has a domain-specific fault, remediation, verification and dependency.
const definitions=[
['linuxpkg','Repository trust failure','linux','repo','untrusted','trusted','apt-cache policy','Repair-LabRepository','apt-cache policy','Package installation blocked until repository trust is restored.'],
['linuxacl','Linux file access','linux','acl','denied','allowed','getfacl /srv/atlas','Grant-LabReadAccess','getfacl /srv/atlas','Grant only approved group read access.'],
['linuxsvc','Linux web service down','linux','web','inactive','active','systemctl status nginx','sudo systemctl restart nginx','curl -I http://localhost','Restore the service after reviewing its state.'],
['linuxmac','SELinux label mismatch','linux','label','incorrect','correct','ls -Z /srv/atlas','sudo restorecon -v /srv/atlas','ls -Z /srv/atlas','Restore expected context without disabling enforcement.'],
['bsdsvc','FreeBSD service stopped','linux','bsd','stopped','running','service nginx status','service nginx start','service nginx status','Restore the approved service in the FreeBSD model.'],
['route','Missing gateway route','network','route','missing','present','ip route','Repair-LabDefaultRoute','ip route','Restore the documented default route.'],
['dhcp','DHCP scope exhausted','network','dhcp','exhausted','available','Get-LabDhcpScope','Expand-LabDhcpScope','Get-LabDhcpScope','Expand into a preapproved nonoverlapping range.'],
['vlan','Switch trunk mismatch','network','vlan','missing','allowed','show interfaces trunk','Allow-LabVlan20','show interfaces trunk','Restore VLAN 20 on the intended trunk.'],
['fw','Scoped firewall denial','network','firewall','denied','allowed','Get-LabFirewallFlow','Allow-LabApprovedFlow','Get-LabFirewallFlow','Permit only the approved application flow.'],
['lb','Backend probe failure','network','backend','unhealthy','healthy','Get-LabBackendHealth','Repair-LabBackendProbe','Get-LabBackendHealth','Correct the backend health check.'],
['mount','Missing filesystem mount','storage','mount','unmounted','mounted','findmnt /srv/data','Mount-LabData','findmnt /srv/data','Restore the verified virtual data filesystem.'],
['raid','Degraded mirror','storage','raid','degraded','optimal','cat /proc/mdstat','Replace-LabRaidMember','cat /proc/mdstat','Use the verified simulated spare and complete rebuild.'],
['san','Storage path failure','storage','path','degraded','redundant','multipath -ll','Restore-LabStoragePath','multipath -ll','Restore the failed redundant storage path.'],
['thin','Thin pool near exhaustion','storage','thin','critical','headroom','lvs','Extend-LabThinPool','lvs','Extend the pool using approved virtual capacity.'],
['quota','Project quota exceeded','storage','quota','exceeded','available','quota -s','Reclaim-LabProjectTemp','quota -s','Remove only approved synthetic temporary data.'],
['vmware','VMware guest network outage','virtual','vmnet','disconnected','connected','Get-LabPortGroup','Connect-LabGuestNic','Get-LabPortGroup','Connect the guest to its approved port group.'],
['hyperv','Hyper-V checkpoint backlog','virtual','checkpoint','pending','merged','Get-VMSnapshot -VMName LAB01','Merge-LabCheckpoint','Get-VMSnapshot -VMName LAB01','Merge the simulated approved checkpoint through the manager.'],
['kvm','KVM guest stopped','virtual','kvm','shut off','running','virsh domstate lab01','virsh start lab01','virsh domstate lab01','Start the approved guest.'],
['cluster','Cluster resource pressure','virtual','capacity','insufficient','reserved','Get-LabClusterCapacity','Reserve-LabFailoverCapacity','Get-LabClusterCapacity','Restore failover capacity before migrations.'],
['vmops','Host outage recovery','virtual','guest','offline','online','Get-LabGuestHealth','Recover-LabGuest','Get-LabGuestHealth','Recover the guest only when storage and failover capacity are healthy.']
];
export const newLabs=definitions.map(([id,title,area,key,bad,good,inspect,repair,verify,brief])=>({id,title,area,key,bad,good,commands:[inspect,repair,verify],brief,done:s=>s.ext?.[key]===good}));
export function extensionState(id){return Object.fromEntries(newLabs.map(l=>[l.key,l.id===id?l.bad:l.good]))}
export function extensionHealth(s){const e=s.ext??extensionState('');const network=e.route==='present'&&e.vlan==='allowed'&&e.firewall==='allowed';const storage=e.mount==='mounted'&&e.thin==='headroom';return {linuxWeb:network&&e.web==='active'&&e.backend==='healthy',network,storage,storageRedundancy:e.raid==='optimal'&&e.path==='redundant',virtualGuest:network&&storage&&e.vmnet==='connected'&&e.guest==='online'&&e.kvm==='running',failoverReady:e.capacity==='reserved'&&e.path==='redundant'}}
export function registerExtension(add){for(const l of newLabs){const report=s=>`${l.title}: ${s.ext[l.key]}`;add(l.commands[0],report);if(l.commands[2]!==l.commands[0])add(l.commands[2],s=>s.ext[l.key]===l.good?'HTTP/1.1 200 OK':'Connection failed: service unavailable');add(l.commands[1],s=>{if(l.id==='vmops'&&(!extensionHealth(s).storage||!extensionHealth(s).failoverReady))throw Error('Recovery blocked: storage or failover capacity unavailable');s.ext[l.key]=l.good;return `${l.title}: ${l.good} (simulated)`})}}
