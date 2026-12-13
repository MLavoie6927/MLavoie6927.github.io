"""Generate an original curated cloud reference corpus. No network or CLI invocation."""
from pathlib import Path
import json,re
p=Path(__file__).resolve().parent
out=[]
for line in (p/'cloud-focus.txt').read_text().splitlines():
 if not line or line.startswith('#'):continue
 if line.startswith('@'):
  area,domain,modules,ref,_=line[1:].split('|');modules=list(map(int,modules.split(',')));continue
 syntax,purpose=line.rsplit('|',1)
 azure=area.startswith(('Azure','Microsoft'))
 expression=area in ('Azure Sentinel KQL','Google Cloud Security Operations','Google Cloud Logging')
 if area=='Azure CLI':
  base=syntax.split()[1];source='https://learn.microsoft.com/en-us/cli/azure/'+base
 elif area=='Google Cloud CLI':source='https://docs.cloud.google.com/sdk/gcloud/reference/'+syntax.split()[1]
 elif area=='Azure PowerShell':source='https://learn.microsoft.com/en-us/powershell/module/'+re.match(r'[A-Za-z.]+',ref).group().lower()+'/' if ref else 'https://learn.microsoft.com/en-us/powershell/azure/'
 elif area=='Microsoft Graph PowerShell':source='https://learn.microsoft.com/en-us/powershell/microsoftgraph/overview'
 elif area=='Azure Sentinel KQL':source='https://learn.microsoft.com/en-us/kusto/query/'
 elif area=='Google Cloud Logging':source='https://docs.cloud.google.com/logging/docs/view/logging-query-language'
 elif area=='Google Cloud Security Operations':source='https://docs.cloud.google.com/chronicle/docs/investigation/udm-search'
 else:source='https://docs.cloud.google.com/bigquery/docs/reference/bq-cli-reference'
 if area=='Azure PowerShell':source='https://learn.microsoft.com/en-us/powershell/azure/' # mixed submodules: use authoritative overview
 note=('Query example, not a shell command. Confirm available tables/fields, parser or connector coverage, selected time window and access.' if expression else 'Command reference; bare command names may require resource identifiers and mandatory options. Replace example identifiers, inspect local help, validate current account and scope. Changes require authorization, impact review and cost checks. ATLAS never runs this command.')
 helptext=(syntax.split(' --')[0]+' --help' if area in ('Azure CLI','Google Cloud CLI') and not syntax.endswith('--help') else 'Get-Help '+syntax.split()[0]+' -Full' if area in ('Azure PowerShell','Microsoft Graph PowerShell') else '')
 # Some commands have positional arguments. Do not manufacture help strings for these; use the source group documentation instead.
 out.append(dict(syntax=syntax,title=purpose,area=area+' / '+domain,modules=modules,source=source,kind='expression' if expression else 'reference only',note=note,origin='Curated cloud reference',family=syntax.split()[0] if not expression else ref,version='Curated; installed CLI and service/API compatibility not independently verified'))
assert len(out)==len({re.sub(r'\s+',' ',x['syntax'].lower()).strip() for x in out})
(p/'cloud-focus.js').write_text('// Generated from cloud-focus.txt by build-cloud-focus.py. Original descriptions.\nexport const cloudFocus='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(out))
