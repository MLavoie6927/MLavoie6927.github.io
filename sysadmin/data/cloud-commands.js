// Reference syntax for authorized lab systems only. No command is executed by ATLAS.
const lines=`aws ec2 describe-instances|AWS|Compute inventory|Review state, subnet, security groups and IAM profile; scope production output with filters.
aws ec2 describe-instance-status --include-all-instances|AWS|Instance status checks|Distinguish instance and system checks from application health.
aws ec2 describe-route-tables|AWS|VPC routing|Confirm subnet associations and next hops.
aws s3api get-public-access-block --bucket atlas-example|AWS|Bucket public access settings|Use an authorized synthetic bucket name; account settings also matter.
aws cloudwatch describe-alarms|AWS|Alarm inventory|Inspect missing-data treatment and configured actions.
aws ssm describe-instance-information|AWS|Managed node inventory|Check agent, network and role registration.
aws rds describe-db-instances|AWS|Database instance inventory|Review engine, status, backup retention and network placement.
az vm list -d|Azure|VM inventory|Choose intended subscription; status and IP data may be sensitive.
az network nic list-effective-nsg --name labnic --resource-group atlas|Azure|Effective NSG rules|Synthetic NIC and group; permissions required.
az network nic show-effective-route-table --name labnic --resource-group atlas|Azure|Effective routes|Compare effective next hop with intended topology.
az role assignment list --scope /subscriptions/SUBSCRIPTION_ID|Azure|Role assignments|Substitute approved scope; include inherited roles in analysis.
az monitor activity-log list|Azure|Activity log|Management-plane activity, not all data-plane operations.
gcloud compute instances list|GCP|Compute inventory|Check active project and zone.
gcloud compute firewall-rules list|GCP|Firewall inventory|Hierarchical policies may also apply.
gcloud projects get-iam-policy atlas-lab|GCP|Project IAM policy|Synthetic project; inspect bindings and conditions.
gcloud storage buckets list|GCP|Bucket inventory|Verify project and credentials scope.
gcloud logging read 'severity>=ERROR' --limit=20|GCP|Recent errors|Filter authorized logs and avoid exporting sensitive records.
oci compute instance list --compartment-id COMPARTMENT_OCID|OCI|Instance inventory|Replace placeholder with approved compartment OCID.
oci network vcn list --compartment-id COMPARTMENT_OCID|OCI|Virtual network inventory|Confirm tenancy and region.
docker ps -a|Containers|Container inventory|Includes stopped containers; inspect correct context.
docker inspect atlas-web|Containers|Container configuration|Output can include sensitive environment variables.
docker image inspect atlas-web:lab|Containers|Image metadata|Review immutable digest and configuration.
docker volume ls|Containers|Volume inventory|Do not prune without backup and ownership review.
podman info|Containers|Runtime configuration|Check rootless mode and storage driver.
kubectl get --raw /readyz|Kubernetes|API readiness|API access and auth required; does not prove application health.
kubectl get nodes -o wide|Kubernetes|Node inventory|Review readiness, versions and placement.
kubectl get pods -n atlas|Kubernetes|Pod inventory|Namespace scoped; inspect ready counts and status.
kubectl describe pod atlas-web -n atlas|Kubernetes|Pod events|Check scheduling, image and probe failures.
kubectl logs atlas-web -n atlas --previous|Kubernetes|Previous container logs|Specify container in multi-container Pod; output may contain sensitive data.
kubectl get endpointslices -n atlas|Kubernetes|Service endpoints|Compare labels, selectors and readiness.
kubectl get deployment atlas-web -n atlas|Kubernetes|Deployment readiness|Check desired, updated and available replicas.
kubectl rollout status deployment/atlas-web -n atlas|Kubernetes|Rollout verification|Deployment success is not an end-to-end health check.
kubectl get pvc -n atlas|Kubernetes|Persistent claims|Review Pending claims and storage class.
kubectl get networkpolicy -n atlas|Kubernetes|Network isolation inventory|Confirm CNI policy enforcement.
kubectl auth can-i get secrets -n atlas|Kubernetes|Authorization check|Current context identity and scope matter.
helm list -n atlas|Helm|Release inventory|Check deployed release and revision.
helm template atlas-web ./chart|Helm|Render chart|Review output; does not validate live behavior.
argocd app get atlas-web|GitOps|Sync and health status|Check desired and deployed revision.
oc get clusteroperators|OpenShift|Operator health|Cluster-level authorization required.
Get-WebAppPoolState -Name AtlasWeb|IIS|Pool status|Requires IIS WebAdministration module.
Start-WebAppPool -Name AtlasWeb|IIS|Start approved pool|Investigate cause and validate application response.
Get-WebBinding|IIS|Binding inventory|Check site and certificate mapping.
apachectl -S|Apache|Virtual host mapping|Command name varies by distribution.
apachectl configtest|Apache|Configuration syntax test|Syntax success is not runtime success.
nginx -t|NGINX|Configuration validation|May require privileges to read referenced files.
haproxy -c -f /etc/haproxy/haproxy.cfg|HAProxy|Configuration validation|Use approved configuration path.
systemctl status php-fpm|PHP|Service status|Unit name depends on distribution.
jcmd PID Thread.print|Java|Thread diagnostics|Use approved process and protect diagnostic output.
dotnet --list-runtimes|.NET|Installed runtimes|Check application target runtime compatibility.
node --version|Node.js|Runtime version|Compare with supported application dependency range.
rabbitmqctl list_queues name messages consumers|RabbitMQ|Queue health|Check correct vhost and authorized broker node.
kafka-consumer-groups.sh --bootstrap-server lab:9092 --describe --group atlas|Kafka|Consumer lag|Use approved broker and authentication configuration.
SELECT name, state_desc FROM sys.databases|SQL Server|Database state|Read-only metadata query with appropriate visibility.
DBCC CHECKDB (AtlasLab) WITH NO_INFOMSGS|SQL Server|Integrity validation|Can consume substantial resources; use approved maintenance window.
SELECT * FROM pg_stat_replication|PostgreSQL|Primary replication status|View may be restricted; check lag and state.
SELECT pg_is_in_recovery()|PostgreSQL|Recovery role|True indicates standby/recovery state.
SHOW REPLICA STATUS|MySQL|Replication status|Version dependent; MariaDB syntax may differ.
SHOW FULL PROCESSLIST|MySQL|Connection diagnostics|Output may expose query data.
SELECT name, open_mode FROM v$pdbs|Oracle|PDB state|Requires approved administrative visibility and multitenant context.
rs.status()|MongoDB|Replica set status|Use authorized mongosh session.
redis-cli INFO memory|Redis|Memory statistics|Protect credentials and use authorized endpoint.
redis-cli INFO persistence|Redis|Persistence statistics|Inspect last successful snapshot and AOF status.
EXPLAIN SELECT id FROM orders WHERE id = 42|SQL|Query plan|Example synthetic table; syntax and execution semantics vary by engine.`;
export const cloudCommands=lines.split('\n').map((line,i)=>{const [syntax,area,title,note]=line.split('|');return {id:'cmd-v60-'+(i+1),syntax,area,title,note}});
export const cloudErrors=[
['AccessDenied','Cloud identity denial','Inspect identity, resource, action, explicit deny, organization policy and resource policy; do not grant broad administrator access.'],['AuthorizationFailed','Azure authorization failure','Confirm tenant, subscription, scope, role assignment and propagation.'],['ImagePullBackOff','Kubernetes image pull failure','Check image name, digest, registry availability and authorized pull credentials.'],['CrashLoopBackOff','Repeated container restart','Inspect previous logs, exit reason, config, probes and resources; preserve evidence before remediation.'],['FailedScheduling','No eligible node','Inspect events, requests, taints, affinity, quota and storage placement.'],['HTTP 502','Bad gateway','Inspect proxy upstream, name resolution, TLS and connection response.'],['HTTP 503','Service unavailable','Check application readiness, pool or backend health, overload and maintenance state.'],['SQLSTATE 40P01','PostgreSQL deadlock detected','Review transaction order and deadlock logs; implement bounded retries and reduce transaction scope.'],['SQLSTATE 53300','Too many PostgreSQL connections','Check connection pool waits, leaks, max_connections and server capacity.'],['ORA-12514','Oracle listener service unknown','Check service name, listener registration and database/PDB state.'],['OOM command not allowed','Redis memory limit reached','Check maxmemory and eviction policy; reclaim approved cache or resize based on evidence.'],['WAL archive gap','Recovery chain incomplete','Stop restore attempt; locate required verified log segments or choose documented alternative recovery point.']].map(([code,title,note])=>({code,title,note}));
