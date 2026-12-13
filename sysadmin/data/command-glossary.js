import {specialistCommands} from './cloud-specialists.js';
import {cloudDeepCommands} from './cloud-deep-dive.js';
// ATLAS 101.0 — central, deterministic cross-reference for exact syntax, modules, and simulation boundaries.
import {commands} from './commands.js';
import {sections,lessons} from './lessons.js';
import {labs,commandNames} from '../src/engine.js';
import {additionalCommands,scriptCommands} from './command-additions.js';
import {curatedExamples} from './command-library/curated.js';
import {awsTemplates} from './command-library/aws-models.js';
import {legacyIds} from './command-library/legacy-ids.js';
import {v121Ids} from './command-library/v121-ids.js';
import {cloudFocus} from './command-library/cloud-focus.js';
import {operationsExamples} from './command-library/operations-v122.js';
export const normalizeCommand=s=>String(s).trim().replace(/\s+/g,' ').toLowerCase();
const moduleById=new Map(sections.map(s=>[s.milestone,s]));
// The older lab definitions omit milestone metadata. Keep an explicit ID-to-module map so
// rearranging the lab list cannot silently associate an incident with a different subject.
const legacyGroups={6:['cpu'],7:['memory','ecc'],8:['thermal','driver'],9:['boot','secure'],11:['disk'],12:['dns','role'],13:['print','registry','task'],17:['user','group'],16:['ou'],18:['gpo'],19:['repl','time','cert'],20:['sync','mfa','ca','pim'],21:['linuxpkg'],22:['linuxacl'],23:['linuxsvc'],24:['linuxmac'],25:['bsdsvc'],26:['route'],27:['dhcp'],28:['vlan'],29:['fw'],30:['lb'],31:['mount'],32:['raid'],33:['san'],34:['thin'],35:['quota'],36:['vmware'],37:['hyperv'],38:['kvm'],39:['cluster'],40:['vmops'],41:['aws'],42:['azure'],43:['gcp'],44:['hybrid'],45:['finops'],46:['docker'],47:['kubeapi'],48:['kubesvc'],49:['gitops'],50:['kubeschedule'],51:['iis'],52:['nginxconf'],53:['haproxy'],54:['runtime'],55:['queue'],56:['sqlagent'],57:['postgres'],58:['redis'],59:['dbpool'],60:['pitr']};
const legacy=new Map(Object.entries(legacyGroups).flatMap(([m,ids])=>ids.map(id=>[id,+m])));
export const labModule=l=>l.milestone??legacy.get(l.id);
const byCommand=new Map();
for(const l of labs)for(const c of new Set(l.commands.map(normalizeCommand))){if(!byCommand.has(c))byCommand.set(c,[]);byCommand.get(c).push(l)}
const supported=new Set(commandNames.map(normalizeCommand));
// Curated area routing is deliberately narrower than a whole-category blanket assignment.
const areas={Hardware:[6,7,8,10],Windows:[11,13,14],Storage:[31,35],Firmware:[9], 'Windows Server':[12],Recovery:[15,82],Networking:[26,27,30],Identity:[16,17,19],'Group Policy':[18],PKI:[19,68],Entra:[20,70],PowerShell:[15,76],AWS:[41],Azure:[42],GCP:[43],OCI:[44],Containers:[46],Kubernetes:[47,48,50],Helm:[49],GitOps:[49],OpenShift:[49],IIS:[51],Apache:[52],NGINX:[52],HAProxy:[53],PHP:[54],Java:[54],'.NET':[54],'Node.js':[54],RabbitMQ:[55],Kafka:[55],'SQL Server':[56,60],PostgreSQL:[57,60],MySQL:[57],Oracle:[58],MongoDB:[58],Redis:[58],SQL:[59],'Microsoft 365':[61],'Exchange Online':[62],'Exchange Server':[62],'SharePoint Online':[63],Teams:[63],Intune:[64],Defender:[66,69],BitLocker:[68],LUKS:[68],Suricata:[69],SNMP:[71],Prometheus:[72],Alertmanager:[72],PromQL:[72],'Windows Event Collector':[73],Bash:[77],Python:[77],Ansible:[78],Terraform:[79],OpenTofu:[79],Puppet:[79],Git:[80],Linux:[21,22,23,24],FreeBSD:[25],OpenBSD:[25],Solaris:[25],AIX:[25],macOS:[25],Network:[26,28],DNS:[27],NTP:[27],Switching:[28],Routing:[28],'Hyper-V':[37],KVM:[38],Proxmox:[38,39]};
const specific=[
[/^get-ciminstance win32_processor$|^msinfo32$/, [6,8]], [/^get-ciminstance win32_computersystem$/, [7,8]], [/^get-ciminstance win32_operatingsystem$/, [10,11]], [/^get-process$|^get-counter$/, [6,10,14]], [/^get-pnpdevice$/, [8,11]], [/^get-service$|^get-scheduledtask|^get-itemproperty|^reg export/, [13,76]], [/^get-volume|^get-disk|^get-physicaldisk/, [11,31,35]], [/^get-winevent|^wevtutil/, [13,69,73]], [/^get-netfirewall|^auditpol/, [29,66]], [/^get-hotfix|^get-authenticodesignature|^get-printer/, [65]], [/^get-adforest|^get-addomain/, [16]], [/^get-aduser|^enable-adaccount|^get-adgroupmember|^add-adgroupmember|^get-adserviceaccount/, [17]], [/^get-adorganizationalunit|^new-adorganizationalunit/, [16,17]], [/^repadmin|^dcdiag|^w32tm|^klist/, [19]], [/^aws cloudwatch|^aws ssm/, [41,45,71]], [/^aws rds/, [41,60]], [/^az monitor/, [42,71]], [/^gcloud logging/, [43,73]], [/^kubectl get --raw|^kubectl get nodes/, [47,50]], [/^kubectl get endpointslices|^kubectl get deployment|^kubectl get pvc|^kubectl get networkpolicy|^kubectl auth/, [48,50]], [/^kubectl rollout/, [49,50]], [/^cat \/etc\/os-release|^uname|^apt-cache|^dnf|^zypper/, [21]], [/^findmnt|^getfacl|^id alice|^visudo/, [22,31]], [/^systemctl|^sudo systemctl|^ps aux|^ss -lnt$/, [23]], [/^sshd|^getenforce|^ls -z|^sudo restorecon|^nft|^ss -lntup/, [24,66]], [/^logger/, [73]], [/^lsblk|^blkid/, [31]], [/^cat \/proc\/mdstat/, [32]], [/^multipath/, [33]], [/^pvs|^vgs|^lvs/, [34]], [/^smartctl|^quota/, [35]], [/^get-vmsnapshot/, [37,39]], [/^pvecm/, [39]], [/^get-mguser -top|^get-mgauditlogsignin/, [20]], [/^get-mgorganization|^get-mgsubscribedsku|^get-mguserlicensedetail/, [61]], [/^get-command|^get-service \|/, [15,76]], [/^git diff --check|^git status --short/, [80,93,95]]
];
const detail={
'help':'List every exact command accepted by the local simulator.',
'stop-process -name labworker':'Stop the synthetic runaway labworker and reduce modeled CPU utilization.',
'get-memorystatus':'Report modeled RAM usage and LabCache private bytes; this name is not a standard Windows cmdlet.',
'restart-service -name labcache':'Recycle the synthetic LabCache service and reduce simulated RAM pressure.',
'get-hardwarehealth':'Display the simulated ECC error count, temperature and driver state; this is not a standard hardware cmdlet.',
'repair-labhardware -component dimm':'Clear the modeled ECC fault after a simulated approved DIMM repair.',
'repair-labhardware -component fan':'Restore the modeled cooling fan and reduce the synthetic temperature.',
'repair-labhardware -component driver':'Restore the synthetic device driver state to OK.',
'get-labfirmware':'Display the modeled boot mode, Secure Boot setting and TPM state.',
'set-labboot -mode uefi':'Change the virtual boot profile to UEFI; no actual firmware or disk is modified.',
'enable-labsecureboot':'Enable Secure Boot in the model; requires its UEFI boot profile.',
'clear-labtemp':'Reclaim simulated temporary files and reduce modeled disk usage.',
'get-labregistry':'Display the virtual registry settings used by the exercise.',
'set-labregistry -auditmode 1':'Set the synthetic AuditMode registry value to 1; no actual registry is accessed.',
'enable-scheduledtask -taskname atlasmaintenance':'Enable the example scheduled task named AtlasMaintenance.',
'get-adorganizationalunit':'Query organizational units in the Active Directory simulator. Real usage normally specifies an identity or filter.',
'link-labgpo':'Link the simulated workstation baseline GPO to the Workstations OU.',
'repair-labreplication':'Restore the modeled RPC connectivity and directory replication health.',
'get-labcertificate':'Report the modeled portal TLS certificate validity.',
'renew-labcertificate':'Renew the synthetic portal certificate and set validity to Valid.',
'get-labidentity':'Show modeled sync health, Alice MFA enrollment, Conditional Access and PIM state.',
'resume-labsync':'Resume the synthetic hybrid identity connector and mark sync healthy.',
'register-labmfa -user alice':'Record modeled MFA enrollment for Alice without collecting credentials.',
'enable-labconditionalaccess':'Enable the modeled pilot Conditional Access policy.',
'enable-labpim':'Configure the simulated eligible role state.',
'get-eventlog -logname system':'Read classic System event log entries; the simulator returns its own audit events.',
'get-labhealth':'Display the simulation’s derived service and dependency health indicators.',
'curl -i http://localhost':'Request the local HTTP response, including response headers and body; the simulator returns modeled service results.',
'service nginx start':'Start the NGINX service through the FreeBSD service wrapper.',
'findmnt /srv/data':'Show mount information for the specified filesystem target.',
'get-labdhcpscope':'Show whether the simulated DHCP scope has available addresses.',
'get-labfirewallflow':'Show the modeled allow/deny status of the approved flow.',
'get-labbackendhealth':'Show the modeled backend probe health.',
'get-labportgroup':'Show the guest’s virtual port-group connection state.',
'get-labclustercapacity':'Show the virtual cluster’s failover capacity state.',
'get-labguesthealth':'Show the simulated guest availability state.',
'validate-labsecretrotation':'Verify the simulated consumers use the replacement secret and retire the old synthetic version.',
'rescan-labpackage':'Validate that the modeled affected package is remediated and record rescan evidence.',
'get-labbackupchain':'Display the database backup base, WAL continuity, restore isolation and validation state.',
'validate-labrestoreddatabase':'Check that an isolated restore exists and mark the synthetic row-count and integrity checks validated.'
};
for(const name of ['dns','spooler','w3svc','w32time','ntds']){const names={dns:'DNS Server',spooler:'Print Spooler',w3svc:'World Wide Web Publishing Service',w32time:'Windows Time',ntds:'Active Directory Domain Services'};for(const verb of ['get','start','stop'])detail[`${verb}-service -name ${name}`]=`${{get:'Query the status of',start:'Start',stop:'Stop'}[verb]} the ${names[name]} service${verb==='get'?'.':'; an approved maintenance change and dependency review are required on real systems.'}`}
const unlinkedModules={'help':[93],'get-eventlog -logname system':[13,73],'get-labhealth':[91,92],'get-service -name ntds':[16,19],'stop-service -name dns':[12,27],'stop-service -name spooler':[13],'get-service -name w3svc':[51],'start-service -name w3svc':[51],'stop-service -name w3svc':[51],'get-service -name w32time':[19,27],'start-service -name w32time':[19,27],'stop-service -name w32time':[19,27]};
const humanize=x=>x.replace(/([a-z0-9])([A-Z])/g,'$1 $2').replace(/([A-Z])([A-Z][a-z])/g,'$1 $2').replace(/-/g,' ').trim();
const isSynthetic=s=>/^[a-z]+-lab/i.test(s)||/^(Get-MemoryStatus|Get-HardwareHealth|help)$/i.test(s);
function modeledPurpose(s,l){const key=normalizeCommand(s);if(detail[key])return detail[key];if(!l)return '';const i=l.commands.findIndex(c=>normalizeCommand(c)===key);const phrase=humanize(s.replace(/^[A-Za-z]+-Lab/,'')).toLowerCase();if(i===0)return `Display the modeled ${phrase} evidence for ${l.title.toLowerCase()}.`;if(i===1)return `Perform the simulated ${phrase} remediation. ${l.brief}`;return `Validate the modeled ${phrase} state after remediation in “${l.title}”. ${l.brief}`;}
const entries=new Map();
function insert(c){const key=normalizeCommand(c.syntax);const old=entries.get(key);const related=byCommand.get(key)??[];const mods=new Set([...(old?.modules??[]),...(c.modules??[]),...related.map(labModule),...(unlinkedModules[key]??[])]);if(!c.modules){const match=specific.find(([r])=>r.test(key));for(const m of match?.[1]??areas[c.area]??[])mods.add(m)}const synthetic=isSynthetic(c.syntax);const kind=(c.area==='PromQL'||/^(SELECT |SHOW REPLICA STATUS|SHOW FULL PROCESSLIST|DBCC |EXPLAIN |rs\.status\(|#!|ansible\.builtin\.|json\.loads\(|Path\(|f\.read\(|len\(|isinstance\(|print\(|floor\(|up\{|sum by )/i.test(c.syntax))?'expression':synthetic?'simulator-only':supported.has(key)?'real + simulated':'reference only';const purpose=old?.purpose??(synthetic?modeledPurpose(c.syntax,related[0])||c.title:detail[key]??c.title);entries.set(key,{syntax:old?.syntax??c.syntax,area:old?.area??c.area,purpose,note:old?.note??c.note,kind:old?.kind??(supported.has(key)?kind:c.template?'operation template':c.kind??kind),source:old?.source??c.source,origin:old?.origin??c.origin,family:old?.family??c.family,version:old?.version??c.version,required:old?.required??c.required,optional:old?.optional??c.optional,help:old?.help??c.help,simulated:supported.has(key),modules:[...mods].filter(m=>moduleById.has(m)).sort((a,b)=>a-b),labs:related.map(l=>l.id)});}
for(const c of commands)insert(c);
for(const c of [...additionalCommands,...scriptCommands])insert(c);
for(const key of supported){if(entries.has(key))continue;const related=byCommand.get(key)??[],l=related[0];const syntax=l?.commands.find(c=>normalizeCommand(c)===key)??key;const synthetic=isSynthetic(syntax);const purpose=detail[key]??modeledPurpose(syntax,l);if(!purpose)throw Error('Missing command description: '+syntax);insert({syntax,area:synthetic?'ATLAS simulation':/service|process|eventlog|scheduledtask|adorganizational/i.test(syntax)&&!/^service nginx/i.test(syntax)?'Windows':/^findmnt|^curl|^service nginx/i.test(syntax)?'Linux / UNIX':'Lab workflow',title:purpose,note:synthetic?'ATLAS-only action; does not invoke a real operating system, service, tenant or hardware.': 'Real command syntax or scoped example; simulator behavior is simplified. Use only with authorization, review permissions and dependencies before changing state.',modules:[...related.map(labModule),...(unlinkedModules[key]??[])]});}
for(const c of [...curatedExamples,...awsTemplates,...operationsExamples,...cloudDeepCommands,...cloudFocus,...specialistCommands])insert(c);
// Module context is distinct from explicit lesson mentions, which are matched only on whole command tokens.
const escapeRegex=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
// Preserve old deep links even when alphabetical order changes. Newly assigned IDs are stable for this release.
const legacyCount=Math.max(...Object.values(v121Ids).map(id=>Number(id.split('-').at(-1))));
let nextId=legacyCount+1;
const lessonText=lessons.map(l=>[l,[l.mechanism,l.procedure,l.verify,l.risk].join('\n')]);
export const glossary=[...entries.values()].sort((a,b)=>a.syntax.localeCompare(b.syntax,'en',{sensitivity:'base'})).map(c=>{
 const key=normalizeCommand(c.syntax), pattern=new RegExp('(?:^|[^\\w-])'+escapeRegex(c.syntax)+'(?=$|[^\\w-])','i');
 const mentions=c.kind==='operation template'||c.syntax==='help'||c.syntax==='up'||c.area.startsWith('Web engineering')?[]:lessonText.filter(([l,t])=>pattern.test(t)).map(([l])=>l);
 return {...c,id:v121Ids[key]??legacyIds[key]??'glossary-'+nextId++,origin:c.origin??'Legacy / simulator reference',family:c.family??c.syntax.split(/\s+/)[0],modules:[...new Set([...c.modules,...mentions.map(l=>l.milestone)])].sort((a,b)=>a-b),lessonIds:mentions.map(l=>l.id)};
});
const syntaxMap=new Map(glossary.map(c=>[normalizeCommand(c.syntax),c]));
const idMap=new Map(glossary.map(c=>[c.id,c]));
const moduleIndex=new Map(sections.map(s=>[s.milestone,[]]));
for(const c of glossary)for(const m of c.modules)moduleIndex.get(m)?.push(c);
export const commandsForModule=m=>moduleIndex.get(Number(m))??[];
export const glossaryEntry=s=>syntaxMap.get(normalizeCommand(s));
export const glossaryById=id=>idMap.get(id);
export function cloudProvider(c){const a=c.area.toLowerCase(),s=c.syntax.toLowerCase();if(/^(azure|microsoft graph)/.test(a)||/^(az |(?:get|set|new|remove|start|stop|restart|connect|invoke|search|test)-az|(?:get|connect|set|new|remove)-mg)/.test(s))return 'azure';if(/^(google cloud)/.test(a)||/^(gcloud |bq |gsutil )/.test(s))return 'google';return '';}
export const glossaryAreas=[...new Set(glossary.map(c=>c.area))].sort((a,b)=>a.localeCompare(b));
const index=glossary.map(c=>({c,text:[c.syntax,c.purpose,c.note,c.area,c.kind,c.family,c.origin,...(c.required??[]).map(x=>x.name),...c.modules.map(m=>moduleById.get(m)?.title??'')].join(' ').toLowerCase()}));
export function filterGlossary({query='',module='',kind='',area='',origin='',provider='',letter='',sort='az',savedOnly=false,favorites=[]}={}){
 const terms=String(query).toLowerCase().trim().split(/\s+/).filter(Boolean),saved=new Set(favorites);
 const list=index.filter(({c,text})=>(!module||c.modules.includes(Number(module)))&&(!kind||c.kind===kind)&&(!area||c.area===area)&&(!provider||cloudProvider(c)===provider)&&(!origin||c.origin===origin)&&(!letter||(letter==='#'?/^[^a-z]/i.test(c.syntax):c.syntax.toUpperCase().startsWith(letter)))&&(!savedOnly||saved.has(c.id))&&terms.every(t=>text.includes(t))).map(x=>x.c);
 if(sort==='za')list.reverse();else if(sort==='relevance'&&terms.length)list.sort((a,b)=>Number(b.syntax.toLowerCase().startsWith(terms[0]))-Number(a.syntax.toLowerCase().startsWith(terms[0]))||Number(b.syntax.toLowerCase().includes(terms.join(' ')))-Number(a.syntax.toLowerCase().includes(terms.join(' '))));
 return list;
}
