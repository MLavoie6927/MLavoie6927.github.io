# Release 60.0 qualification matrix — development preview

Earlier 1–40 implementation coverage is retained (see qualification-v40.md). Each new milestone has substantive initial lessons and a runnable scenario; the remaining scope below is not claimed as implemented. All commands are simulated and vendor references are documentation entry points, not a version-specific audit.

| Milestone | Implemented | Remaining depth |
|---|---|---|
| 41 | AWS compute, VPC, S3, IAM, RDS and security group scenario | Full resource provisioning and policy evaluator |
| 42 | Azure VM, networking, identity, governance and NSG scenario | Full Azure resource graph and policy simulation |
| 43 | GCP compute, storage, operations and IAM scenario | GKE and detailed resource provisioning |
| 44 | OCI, hybrid landing zones, migration and overlap scenario | Detailed OCI and serverless consoles |
| 45 | FinOps curriculum, cost calculator and approved idle compute lab | Realistic multi-provider provisioning, billing and quotas |
| 46 | Docker/Podman, image, volume and data persistence lab | Image lifecycle, build and network runtime model |
| 47 | Kubernetes API, node and scheduler lessons and readiness scenario | etcd and control-plane failure/recovery simulation |
| 48 | Workload, probes, service, PVC, secrets and policy lessons; selector lab | General-purpose object editor, policy evaluator |
| 49 | Helm, GitOps, OpenShift and service mesh; approved drift reconciliation | Chart rendering, operator and mesh state models |
| 50 | Capacity calculator and node scheduling lab | Complete cluster lifecycle, rolling upgrades and drain model |
| 51 | IIS bindings, authentication and pool outage lab | Full binding, ACL and app pool configuration editor |
| 52 | Apache/NGINX/TLS lessons and config rollback scenario | General virtual-host and proxy configuration parser |
| 53 | Load balancing, session persistence and CDN; backend probe lab | Traffic distribution and cache simulation |
| 54 | Java, .NET, Node.js and PHP; approved runtime scenario | Runtime-specific deployment and performance consoles |
| 55 | RabbitMQ, Kafka and API gateway; consumer backlog lab | Message lifecycle, partitions, retries and gateway routing simulation |
| 56 | SQL Server instance, security and maintenance; Agent job lab | SQL engine and database catalog editing |
| 57 | PostgreSQL, MySQL, MariaDB; replica lag lab | Product-specific SQL execution and replication model |
| 58 | Oracle, MongoDB, Redis; cache memory scenario | Oracle and MongoDB interactive consoles |
| 59 | Query plans, locks, deadlocks and pools; connection leak lab | Query execution, transaction and lock graph simulator |
| 60 | Recovery, HA, security, restore estimator and guarded PITR scenario | Actual database backup/log reconstruction, failover state machine |

93 automated Node tests passed; 64 complete lab command sequences covered. JavaScript syntax checks passed. Browser navigation blocked by environment Chromium policy (ERR_BLOCKED_BY_ADMINISTRATOR); no full browser visual, accessibility, vendor/version or live infrastructure qualification. GitHub integration not attempted in this batch; prior write attempt was rejected (403). No live portfolio modification claimed.
