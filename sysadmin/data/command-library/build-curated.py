"""Build-time only: parse reviewed, human-authored command entries."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parent
rows=[]; area=None
sources={'SQL Server':'https://learn.microsoft.com/en-us/sql/t-sql/language-reference','MySQL':'https://dev.mysql.com/doc/refman/en/','Oracle':'https://docs.oracle.com/en/database/oracle/oracle-database/','PostgreSQL':'https://www.postgresql.org/docs/current/','MongoDB':'https://www.mongodb.com/docs/manual/reference/','Redis':'https://redis.io/docs/latest/commands/'}
for line in (root/'curated.txt').read_text().splitlines():
    if not line.strip() or line.startswith('#'):continue
    if line.startswith('@') and line.count('|')==3:
        area,mods,src,note=line[1:].split('|',3);mods=[int(x) for x in mods.split(',')];continue
    syntax,purpose=line.rsplit('|',1);syntax=syntax.strip();purpose=purpose.strip()
    if not syntax or not purpose:raise ValueError(line)
    modules=list(mods);source=src
    if area.startswith('Web engineering'):kind='expression'
    elif re.match(r'^(SELECT |SHOW |EXPLAIN |RESTORE |db\.|rs\.)',syntax,re.I) and area.startswith('Database'):kind='expression'
    else:kind='reference only'
    if area.startswith('Database'):
        for k,v in sources.items():
            if purpose.startswith(k+':') or syntax.lower().startswith({'SQL Server':'sqlcmd','MySQL':'mysql','Oracle':'sqlplus','PostgreSQL':'psql','MongoDB':'mongosh','Redis':'redis-cli'}[k]):source=v;break
    if area=='PowerShell':
        if re.match(r'Get-Net|Get-Dns|Resolve-Dns|Test-NetConnection',syntax,re.I):modules=[15,26,27,29,76]
        elif re.match(r'Get-Disk|Get-Partition|Get-Volume|Get-Storage|Get-VirtualDisk|Get-PhysicalDisk|Get-Smb',syntax,re.I):modules=[15,31,33,34,35,76]
        elif re.match(r'Get-BitLocker|Get-Tpm|Confirm-SecureBoot|Get-Mp',syntax,re.I):modules=[15,66,68,69,76]
        elif re.match(r'Get-CimInstance|Get-Process|Get-Counter|Get-ComputerInfo',syntax,re.I):modules=[6,7,8,10,14,15,76]
        elif re.match(r'Get-WinEvent',syntax,re.I):modules=[13,15,69,73,76]
    if area=='Windows Server':
        if re.match(r'Get-AD|Search-AD',syntax):modules=[16,17,19]
        elif re.match(r'Get-GP',syntax):modules=[18]
        elif re.match(r'Get-Dns|Get-Dhcp',syntax):modules=[12,27]
        elif re.match(r'repadmin|dcdiag|netdom|nltest|klist',syntax):modules=[16,19]
    if area=='Backup recovery and operations':
        if re.match(r'ipmitool',syntax):modules=[88,90]
        elif re.match(r'nvidia|rocm|sinfo|squeue|scontrol|sacct',syntax):modules=[89,90]
        elif re.match(r'pcs|crm_mon|corosync',syntax):modules=[83,85,91,92]
        else:modules=[81,82,84,85,93]
    # A few cross-domain tools receive the documentation reference for their own provider.
    for prefix,url in [('kubectl','https://kubernetes.io/docs/reference/kubectl/'),('helm','https://helm.sh/docs/helm/'),('argocd','https://argo-cd.readthedocs.io/en/stable/user-guide/commands/'),('flux','https://fluxcd.io/flux/cmd/'),('oc ','https://docs.redhat.com/en/documentation/openshift_container_platform/'),('docker','https://docs.docker.com/reference/cli/docker/'),('podman','https://docs.podman.io/en/latest/Commands.html'),('terraform','https://developer.hashicorp.com/terraform/cli/commands'),('tofu','https://opentofu.org/docs/cli/commands/'),('ansible','https://docs.ansible.com/ansible/latest/cli/'),('Get-Mg','https://learn.microsoft.com/en-us/powershell/microsoftgraph/overview'),('Get-EXO','https://learn.microsoft.com/en-us/powershell/exchange/exchange-online-powershell'),('Get-SPO','https://learn.microsoft.com/en-us/powershell/module/sharepoint-online/'),('Get-Team','https://learn.microsoft.com/en-us/powershell/module/teams/'),('nginx','https://nginx.org/en/docs/'),('apachectl','https://httpd.apache.org/docs/2.4/programs/apachectl.html'),('openssl','https://docs.openssl.org/master/man1/'),('promtool','https://prometheus.io/docs/prometheus/latest/command-line/promtool/'),('restic','https://restic.readthedocs.io/'),('virsh','https://libvirt.org/manpages/virsh.html'),('qm ','https://pve.proxmox.com/pve-docs/qm.1.html')]:
        if syntax.startswith(prefix):source=url;break
    if area.startswith('Web engineering'):family=area.split(' / ')[-1]
    else:family=syntax.split()[0]
    rows.append(dict(syntax=syntax,area=area,title=purpose,note=note,modules=modules,kind=kind,source=source,family=family,origin='Curated example',version='Platform/version dependent; verify locally'))
(root/'curated.js').write_text('// Human-authored command examples; generated from curated.txt.\nexport const curatedExamples='+json.dumps(rows,ensure_ascii=True,separators=(',',':'))+';\n')
print(len(rows),'curated examples')
