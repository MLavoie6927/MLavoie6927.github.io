// Supplementary Azure PowerShell, KQL, Google Cloud CLI and BigQuery administration references.
const groups=[
['Azure PowerShell / resource administration',[42,44,45,76],'https://learn.microsoft.com/powershell/azure/',`Get-AzContext|Inspect the active Azure PowerShell tenant and subscription context.
Get-AzSubscription|List subscriptions available to the current identity.
Get-AzResourceGroup -Name rg-lab|Inspect the named resource group and location.
Get-AzResource -ResourceGroupName rg-lab|Enumerate management-plane resources in the group.
Get-AzResourceProvider -ListAvailable|List available resource providers and registration information.
Get-AzLocation|List available Azure resource locations.
Get-AzManagementGroup|List accessible management groups.
Get-AzPolicyAssignment -Scope /subscriptions/SUBSCRIPTION_ID|Inspect policy assignments at the specified scope.
Get-AzPolicyDefinition -Custom|List visible custom policy definitions.
Get-AzPolicyState -Top 20|Inspect a bounded sample of policy compliance state.
Get-AzResourceLock -ResourceGroupName rg-lab|Inspect resource locks in the example group.
Get-AzResourceGroupDeployment -ResourceGroupName rg-lab|List resource group deployment records.
Get-AzResourceGroupDeploymentOperation -ResourceGroupName rg-lab -DeploymentName deployment-lab|Inspect operations from a resource group deployment.
Get-AzRoleAssignment -ResourceGroupName rg-lab|Inspect visible role assignments scoped to the resource group.
Get-AzRoleDefinition -Name Reader|Inspect the Reader role definition.
Get-AzUserAssignedIdentity -ResourceGroupName rg-lab|List user-assigned managed identities.
Get-AzVM -ResourceGroupName rg-lab -Status|Inspect VM instance-view status for the group.
Get-AzVMSize -Location eastus|List VM sizes available in the location.
Get-AzVMExtension -ResourceGroupName rg-lab -VMName vm-lab|Inspect guest extensions for the VM.
Get-AzDisk -ResourceGroupName rg-lab|List managed disks in the group.
Get-AzSnapshot -ResourceGroupName rg-lab|List managed disk snapshots.
Get-AzVmss -ResourceGroupName rg-lab|List virtual machine scale sets.
Get-AzAvailabilitySet -ResourceGroupName rg-lab|List availability sets in the group.
Get-AzNetworkInterface -ResourceGroupName rg-lab|List NIC resource configuration.
Get-AzEffectiveRouteTable -ResourceGroupName rg-lab -NetworkInterfaceName nic-lab|Inspect effective routes on an eligible NIC.
Get-AzEffectiveNetworkSecurityGroup -ResourceGroupName rg-lab -NetworkInterfaceName nic-lab|Inspect effective security rules on an eligible NIC.
Get-AzVirtualNetwork -ResourceGroupName rg-lab|List virtual networks and address spaces.
Get-AzVirtualNetworkPeering -VirtualNetworkName vnet-lab -ResourceGroupName rg-lab|Inspect VNet peerings.
Get-AzNetworkSecurityGroup -ResourceGroupName rg-lab|List network security groups.
Get-AzRouteTable -ResourceGroupName rg-lab|List route table configuration.
Get-AzPublicIpAddress -ResourceGroupName rg-lab|Inspect public IP resource metadata.
Get-AzPrivateEndpoint -ResourceGroupName rg-lab|Inspect private endpoint resources.
Get-AzPrivateDnsZone -ResourceGroupName rg-lab|List private DNS zones.
Get-AzPrivateDnsVirtualNetworkLink -ResourceGroupName rg-lab -ZoneName privatelink.blob.core.windows.net|Inspect private DNS virtual network links.
Get-AzLoadBalancer -ResourceGroupName rg-lab|List load balancer resources.
Get-AzApplicationGateway -ResourceGroupName rg-lab|List Application Gateways.
Get-AzVirtualNetworkGateway -ResourceGroupName rg-lab|List virtual network gateways.
Get-AzVirtualNetworkGatewayConnection -ResourceGroupName rg-lab|List VPN gateway connection resources.
Get-AzStorageAccount -ResourceGroupName rg-lab|Inspect storage account resource metadata, not account keys.
Get-AzKeyVault -ResourceGroupName rg-lab|List vault management-plane metadata.
Get-AzKeyVaultKey -VaultName kv-lab|List accessible key metadata.
Get-AzKeyVaultSecret -VaultName kv-lab|List secret metadata without naming a secret or requesting plaintext.
Get-AzAksCluster -ResourceGroupName rg-lab|Inspect managed AKS clusters.
Get-AzContainerRegistry -ResourceGroupName rg-lab|List container registry resources.
Get-AzWebApp -ResourceGroupName rg-lab|List web app resources.
Get-AzSqlServer -ResourceGroupName rg-lab|List logical SQL servers.
Get-AzSqlDatabase -ResourceGroupName rg-lab -ServerName sql-lab|List databases on the logical server.
Get-AzSqlServerFirewallRule -ResourceGroupName rg-lab -ServerName sql-lab|Inspect SQL server firewall rule configuration.
Get-AzOperationalInsightsWorkspace -ResourceGroupName rg-lab|List Log Analytics workspaces.
Get-AzDiagnosticSetting -ResourceId RESOURCE_ID|Inspect diagnostic export settings for the identified resource.
Get-AzMetricDefinition -ResourceId RESOURCE_ID|Discover metric definitions supported by a resource.
Get-AzActivityLog -StartTime (Get-Date).AddHours(-1) -MaxRecord 20|Read a bounded sample of subscription activity events from the last hour.
Get-AzRecoveryServicesVault -ResourceGroupName rg-lab|List Recovery Services vaults.
Get-AzAdvisorRecommendation|List accessible Azure Advisor recommendations; review context before applying.
Get-AzTag -ResourceId RESOURCE_ID|Inspect tags assigned to the identified resource.`],
['Azure KQL / operational analytics',[42,68,69,73,74],'https://learn.microsoft.com/azure/azure-monitor/logs/log-query-overview',`AzureActivity\n\u007c where TimeGenerated > ago(24h)\n\u007c summarize Operations=count() by OperationNameValue, ActivityStatusValue|Count management-plane activities by operation and outcome over 24 hours.
AzureActivity\n\u007c where TimeGenerated > ago(1h)\n\u007c where ActivityStatusValue =~ "Failure"\n\u007c project TimeGenerated, OperationNameValue, ResourceId, CorrelationId|Review failed management operations and their correlation IDs.
AzureActivity\n\u007c where TimeGenerated > ago(7d)\n\u007c where OperationNameValue =~ "MICROSOFT.AUTHORIZATION/ROLEASSIGNMENTS/WRITE"\n\u007c project TimeGenerated, Caller, ResourceId, ActivityStatusValue|Review role assignment write activity where AzureActivity is collected.
Heartbeat\n\u007c summarize LastSeen=max(TimeGenerated) by Computer\n\u007c where LastSeen < ago(15m)|Identify previously seen computers with stale heartbeat records in the query time range.
Heartbeat\n\u007c summarize Hosts=dcount(Computer) by bin(TimeGenerated, 1h)|Estimate reporting host counts by hour.
Perf\n\u007c where ObjectName == "Processor" and CounterName == "% Processor Time" and InstanceName == "_Total"\n\u007c summarize AvgCPU=avg(CounterValue) by Computer, bin(TimeGenerated, 5m)|Calculate five-minute average CPU values for collected Perf counters.
Syslog\n\u007c where TimeGenerated > ago(1h)\n\u007c summarize Messages=count() by Computer, SeverityLevel|Summarize collected Linux syslog messages by host and severity.
SecurityEvent\n\u007c where EventID == 4625 and TimeGenerated > ago(24h)\n\u007c summarize Failures=count() by Computer, Account|Summarize collected failed Windows logon events by host and account; failures alone do not establish malicious activity.
SigninLogs\n\u007c where TimeGenerated > ago(24h) and ResultType != "0"\n\u007c summarize Failures=count() by AppDisplayName, ResultType|Summarize unsuccessful sign-ins by app and result code where Entra sign-in data is available.
AuditLogs\n\u007c where TimeGenerated > ago(24h)\n\u007c summarize Events=count() by OperationName, Result|Summarize collected directory audit events by operation and result.`],
['Google Cloud CLI / enterprise services',[43,44,45,54,55,58,71,73],'https://cloud.google.com/sdk/gcloud/reference/',`gcloud projects list --filter="lifecycleState:ACTIVE" --format="table(projectId,name,projectNumber)"|Inventory visible active projects.
gcloud config configurations list|List named local CLI configurations.
gcloud auth list|Inspect locally credentialed account names and active account, not token values.
gcloud billing accounts list|List accessible Cloud Billing accounts.
gcloud billing projects describe atlas-example|Inspect billing association for the example project.
gcloud compute project-info describe --project=atlas-example --format="json(quotas)"|Inspect Compute Engine project quota records.
gcloud compute reservations list --project=atlas-example|Inspect Compute Engine reservation inventory.
gcloud compute autoscalers list --project=atlas-example|List autoscaler resources.
gcloud compute target-https-proxies list --project=atlas-example|List HTTPS target proxies.
gcloud compute url-maps list --project=atlas-example|List load balancer URL maps.
gcloud compute ssl-certificates list --project=atlas-example|Inspect Compute Engine SSL certificate metadata.
gcloud certificate-manager certificates list --location=global --project=atlas-example|List Certificate Manager certificate metadata.
gcloud certificate-manager maps list --project=atlas-example|List certificate maps.
gcloud compute security-policies list --project=atlas-example|List Cloud Armor security policies.
gcloud compute security-policies describe policy-lab --project=atlas-example|Inspect Cloud Armor policy configuration.
gcloud compute routers nats list --router=router-lab --region=us-central1 --project=atlas-example|List Cloud NAT configurations on a router.
gcloud compute networks subnets list --project=atlas-example --format="table(name,privateIpGoogleAccess,region)"|Inspect subnet Private Google Access flags.
gcloud compute addresses list --project=atlas-example --filter="status=RESERVED"|Identify reserved addresses for inventory review; check dependencies before cleanup.
gcloud compute instances list --project=atlas-example --filter="status=TERMINATED"|List stopped instances; disks and other resources may still incur cost.
gcloud compute images describe image-lab --project=atlas-example|Inspect a custom image and its source metadata.
gcloud compute instance-groups unmanaged list --project=atlas-example|List unmanaged instance groups.
gcloud compute target-pools list --project=atlas-example|Inspect target pools for supported network load balancers.
gcloud compute networks subnets get-iam-policy subnet-lab --region=us-central1 --project=atlas-example|Inspect subnet IAM where supported.
gcloud iam service-accounts keys list --iam-account=app@atlas-example.iam.gserviceaccount.com --project=atlas-example|Inspect service account key metadata and age, not private keys.
gcloud iam roles describe customRole --project=atlas-example|Inspect a project custom role definition.
gcloud iam policies list --attachment-point=cloudresourcemanager.googleapis.com/projects/PROJECT_NUMBER --kind=denypolicies|List IAM deny policies attached to the supplied project; verify local command support.
gcloud storage buckets notifications list gs://atlas-example-bucket|Inspect bucket notification configurations.
gcloud storage buckets list --project=atlas-example --format="table(name,location,uniformBucketLevelAccess)"|Inspect bucket location and available uniform access metadata.
gcloud logging sinks list --organization=ORG_ID|List authorized organization-level log sinks.
gcloud logging buckets describe _Default --location=global --project=atlas-example|Inspect default log bucket retention settings for a project using global location.
gcloud logging exclusions list --project=atlas-example|List project log exclusions.
gcloud logging metrics describe metric-lab --project=atlas-example|Inspect a user-defined log metric definition.
gcloud alpha monitoring policies list --project=atlas-example|List alerting policies if the installed CLI supports the command group.
gcloud alpha monitoring channels list --project=atlas-example|List notification channels if the installed CLI supports the command group.
gcloud functions describe function-lab --region=us-central1 --project=atlas-example|Inspect function metadata; generation-specific behavior may vary.
gcloud functions list --project=atlas-example --format="table(name,state,environment)"|Inspect function inventory and available status/generation fields.
gcloud run jobs describe job-lab --region=us-central1 --project=atlas-example|Inspect Cloud Run job configuration.
gcloud spanner instances describe spanner-lab --project=atlas-example|Inspect Spanner instance configuration.
gcloud spanner databases list --instance=spanner-lab --project=atlas-example|List databases in a Spanner instance.
gcloud spanner backups list --instance=spanner-lab --project=atlas-example|List Spanner backups in the instance.
gcloud bigtable clusters list --instances=bt-lab --project=atlas-example|List Bigtable clusters in the sample instance.
gcloud bigtable instances describe bt-lab --project=atlas-example|Inspect Bigtable instance metadata.
gcloud redis instances list --region=us-central1 --project=atlas-example|List Memorystore for Redis instances in the region.
gcloud redis instances describe redis-lab --region=us-central1 --project=atlas-example|Inspect a Memorystore instance.
gcloud filestore instances list --project=atlas-example|List Filestore instances.
gcloud filestore backups list --project=atlas-example|List Filestore backups.
gcloud dataproc clusters list --region=us-central1 --project=atlas-example|List Dataproc clusters in the region.
gcloud dataproc jobs list --region=us-central1 --project=atlas-example|List Dataproc job metadata.
gcloud dataflow jobs list --region=us-central1 --project=atlas-example|List Dataflow jobs in the region.
gcloud composer environments list --locations=us-central1 --project=atlas-example|List Cloud Composer environments in the selected location.
gcloud tasks queues list --location=us-central1 --project=atlas-example|List Cloud Tasks queues.
gcloud tasks queues describe queue-lab --location=us-central1 --project=atlas-example|Inspect queue rate limits and retry settings.
gcloud pubsub snapshots list --project=atlas-example|List Pub/Sub snapshots.
gcloud deploy rollouts list --delivery-pipeline=pipeline-lab --release=release-lab --region=us-central1 --project=atlas-example|Inspect rollout metadata for a release.
gcloud kms keys describe key-lab --keyring=ring-lab --location=us-central1 --project=atlas-example|Inspect KMS key purpose and rotation metadata.
gcloud secrets describe secret-lab --project=atlas-example|Inspect secret configuration and replication metadata, not payloads.`],
['Google BigQuery / administrative references',[43,57,59,73],'https://cloud.google.com/bigquery/docs/reference/bq-cli-reference',`bq ls --project_id=atlas-example|List datasets visible in the example project.
bq show --format=prettyjson atlas-example:dataset_lab|Inspect dataset metadata including location and access settings; protect sensitive metadata.
bq ls atlas-example:dataset_lab|List tables in the example dataset.
bq show --schema --format=prettyjson atlas-example:dataset_lab.table_lab|Inspect table schema without reading rows.
bq ls -j --all --max_results=20 --project_id=atlas-example|List a bounded sample of visible project jobs; broad access is required for all users' jobs.
bq show -j --location=US --project_id=atlas-example JOB_ID|Inspect a specified job's metadata and outcome in its actual location.
bq query --use_legacy_sql=false --dry_run 'SELECT COUNT(*) FROM \`atlas-example.dataset_lab.table_lab\`'|Validate a sample query and estimate processing without running it; use the actual dataset location and permissions.
SELECT table_name, table_type FROM \`atlas-example.dataset_lab.INFORMATION_SCHEMA.TABLES\`;|Inspect dataset table names and types in BigQuery.
SELECT table_name, column_name, data_type FROM \`atlas-example.dataset_lab.INFORMATION_SCHEMA.COLUMNS\`;|Inspect BigQuery column metadata without reading application records.
SELECT job_id, state, total_bytes_billed FROM \`region-us\`.INFORMATION_SCHEMA.JOBS_BY_PROJECT WHERE creation_time >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 DAY) LIMIT 100;|Review recent job states and billed bytes in the US multi-region; requires project-level job metadata access.`]
];
// Use a first-pipe delimiter because KQL contains pipeline operators. Multiline examples are represented separately below.
export const specialistCommands=groups.flatMap(([area,modules,source,body])=>{
 const lines=area.startsWith('Azure KQL')?body.split(/\n(?=[A-Z][A-Za-z]+\n\|)/):body.split('\n');
 return lines.filter(Boolean).map(line=>{const at=area.startsWith('Azure KQL')?line.lastIndexOf('|'):line.indexOf('|');const syntax=line.slice(0,at),title=line.slice(at+1);return {syntax,title,area,modules,source,kind:area.startsWith('Azure KQL')||syntax.startsWith('SELECT ')?'expression':'reference only',note:'Reference only; use a scoped authorized environment. Verify installed CLI/module, API and table schema; query output may be sensitive. No live execution in ATLAS.',origin:'Curated example',family:syntax.split(/\s+/).slice(0,3).join(' '),version:'Platform and version dependent'};});
});
