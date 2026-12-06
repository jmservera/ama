targetScope = 'resourceGroup'

@description('Short workload prefix, lower case, 3 to 10 characters.')
@minLength(3)
@maxLength(10)
param workload string = 'forward'
@description('Environment name; drives resource naming and the environment tag. pilot requires the production profile.')
@allowed(['dev', 'test', 'pilot'])
param environmentName string = 'dev'
param location string = resourceGroup().location
@description('Reference to a dated, reviewed region/service/zone capability check for the selected locations. Empty blocks deployment; never put subscription or tenant IDs here.')
param regionCheckReference string = ''
@description('Reference to a dated, reviewed quota check for Container Apps, SQL, IoT and the exact model versions/SKUs/capacities in the selected subscription. Empty blocks deployment; no IDs or secrets.')
param quotaCheckReference string = ''
@description('Mailbox for platform alerts.')
param alertEmail string
@description('Optional Teams Workflows webhook URL for operations alerts.')
@secure()
param teamsWebhookUrl string = ''
@description('Evidence document store. blob is the default; sharepoint needs the M365 steps in the ADR and infra/scripts/grant-sharepoint-access.sh.')
@allowed(['blob', 'sharepoint'])
param evidenceStore string = 'blob'
param sharePointSiteId string = ''
@description('Monthly budget in the billing currency. Notifications above 80 percent actual and 100 percent forecast are not a hard cap.')
@minValue(1)
param monthlyBudget int = 300
param budgetStartDate string = utcNow('yyyy-MM-01')
@description('Enable new job/IoT alert candidates only after separate named-human signal, owner and threshold approval. Defaults disabled; see infra/monitoring-runbooks.md.')
param enableCandidateMonitoringAlerts bool = false
@description('Non-secret reference to separate monitoring activation approval. Empty or whitespace keeps candidates disabled; a string is not approval evidence by itself.')
param monitoringApprovalReference string = ''
@description('Also enable the agent-tasks poison-queue arrival candidate. Needs enableCandidateMonitoringAlerts and monitoringApprovalReference; defaults disabled until the StorageQueueLogs signal is verified.')
param enablePoisonQueueAlertCandidate bool = false
@description('Also enable the AI limit-breach candidate. Needs enableCandidateMonitoringAlerts and monitoringApprovalReference; defaults disabled until owners and limits are approved (OD-51).')
param enableAiLimitAlertCandidate bool = false
@description('Development-only opt-in for Entra-authorized Foundry/portal monitoring queries from public networks. Ingestion and other backing services stay private.')
param allowPublicMonitoringQueries bool = false
@description('Development-only demo opt-in for Entra-authenticated public Foundry access. Other backing services retain their existing network settings.')
param allowPublicFoundryAccess bool = false
@description('Opt-in content-free API/worker OTLP telemetry through managed-identity Azure Monitor collectors. Does not enable agents or queue processing.')
param enableAgentTelemetry bool = false
@description('Existing AppInsights connection name to adopt on redeploy. Fresh projects use application-insights; only one AppInsights connection is allowed.')
param foundryAppInsightsConnectionName string = 'application-insights'
@description('IoT Hub tier for simulated in-use monitoring (ADR 0003 decision 6, issue 140).')
@allowed(['B1'])
param iotHubSku string = 'B1'
@minValue(1)
@maxValue(1)
param iotHubUnits int = 1
@minValue(1)
@maxValue(7)
param iotHubRetentionDays int = 1
@description('Monthly IoT transport allocation in the billing currency, including the keyless Event Hub adapter and endpoints. Alerts only; verify total USD700 headroom before any provisioning.')
@minValue(1)
@maxValue(700)
param iotHubMonthlyCost int = 60
@description('Bootstrap false registers no custom endpoint or route. Set and preserve true only after separately approved IoT sender-role propagation verification.')
param iotHubRoutingReady bool = false
@description('Entra security group that administers the SQL server (no SQL logins exist).')
param sqlAdminGroupName string
param sqlAdminGroupObjectId string
@allowed(['Group', 'User', 'Application'])
param sqlAdminPrincipalType string = 'Group'
@description('Entra app registration client ID protecting the workbench API. Leave empty to deploy without app authentication (not for shared use).')
param entraClientId string = ''
@description('Key Vault and Container App secret name for browser authentication. Retain the private setup-selected name on redeploy; never put the secret value here.')
param entraClientSecretName string = 'entra-client-secret'
@description('Browser credential storage. App-local demo credentials block application redeployment; use deployApplications=false for dependency-only updates. Wrappers discover the deployed tag and refuse an unsafe full deployment.')
@allowed(['keyvault', 'app'])
param entraCredentialStore string = 'keyvault'
@description('Explicit Entra role-value mapping for an existing registration. Empty uses the application defaults. Transitional mappings do not rename tenant roles.')
param entraRoleMap object = {}
@description('Provision private token-only storage and its maintenance identity/job for delegated Microsoft profile photos.')
param enableEntraTokenStore bool = false
@description('Activate EasyAuth token storage only after the maintenance job has successfully written its first SAS secret.')
param entraTokenStoreReady bool = false
@description('Container images. The default placeholder lets infrastructure deploy before application images exist.')
param apiImage string = 'mcr.microsoft.com/k8se/quickstart:latest'
@description('Minimum API replicas. Default 0 permits scale-to-zero for cost-safe demos and cold starts; set 2 explicitly for always-on production replicas.')
@minValue(0)
@maxValue(4)
param apiMinReplicas int = 0
@description('Enable direct model calls from the existing MVP API. Leave false for the proposed separate agent-runner topology; true grants the API model invocation rights and configures AI_ENDPOINT.')
param enableApiAi bool = false
@description('False bootstraps dependencies without exposing placeholder apps. Build/push the real image, provision the auth secret and seed SQL, then redeploy with true.')
param deployApplications bool = true
@description('Omit every agent and background job when false, allowing API-only staging without competing queue or scheduled consumers. Does not stop workloads already deployed in another generation.')
param deployBackgroundWorkloads bool = true
@description('Create the VNet-injected environment and DNS before SQL initialization, without starting workloads.')
param deployEnvironmentOnly bool = false
@description('Opt-in service smoke mode: validate bearer tokens without interactive login or a vault client secret. Requires entraClientId; incompatible with delegated token storage.')
param entraBearerOnly bool = false
param agentImage string = 'mcr.microsoft.com/k8se/quickstart:latest'
@description('Empty means the bootstrap placeholder. Use infra/scripts/deploy.py to preserve an existing job image or resolve the newest registry tag before deploying.')
param orchestratorImage string = ''
param importImage string = 'mcr.microsoft.com/k8se/quickstart:latest'
@description('Deploy Front Door Premium, a WAF policy and a Private Link origin to the internal environment (ADR 0002 decision 6). WARNING: Private Link to the managedEnvironments group of an internal VNet-injected environment is unverified for this configuration (open item). Production profile only; the private endpoint connection needs approval (infra/README.md, Public edge).')
param enablePublicEdge bool = false
@description('Development-only direct HTTPS demo in a separately named environment and subnet. Requires private backing services and browser Entra authentication when applications deploy; incompatible with Front Door.')
param demoDirectIngress bool = false
@description('Demo-only (owner decision 2026-11-20, option A, Refs #2061): host every demo app and job in the single external environment created by demoDirectIngress, with public ingress only on the API, and give the internal scheduled jobs their own managed identity. Requires demoDirectIngress and the development profile. Production is unchanged.')
param demoSingleEnvironment bool = false
@description('Optional edge custom domain (managed TLS certificate). Empty uses the default azurefd.net host.')
param edgeCustomDomain string = ''
@allowed(['Detection', 'Prevention'])
param edgeWafMode string = 'Prevention'
@description('Enable zone redundancy where the region supports it.')
param zoneRedundant bool = false

@description('SQL tier: serverless for dev, provisioned general purpose for pilot (ADR 0002 decision 1), or dtu (Standard S0, 10 DTU) for the cost-capped demo in the development profile only.')
@allowed(['serverless', 'provisioned', 'dtu'])
param sqlTier string = 'serverless'
@description('SQL vCores: serverless maximum or provisioned count.')
@minValue(1)
@maxValue(80)
param sqlVCores int = 2
@description('Serverless only. Auto-pause delay in minutes: -1 disables, otherwise 15 to 10080.')
@minValue(-1)
param sqlAutoPauseDelayMinutes int = 60
@description('SQL backup storage redundancy. Empty derives Zone when zoneRedundant, otherwise Local.')
@allowed(['', 'Local', 'Zone', 'Geo', 'GeoZone'])
param sqlBackupStorageRedundancy string = ''
@description('SQL point-in-time restore window in days (1 to 35).')
@minValue(1)
@maxValue(35)
param sqlBackupRetentionDays int = 14

@description('Production (default) enforces isolation, quarantine and purge protection. Development permits individual explicit opt-outs; choosing development alone relaxes nothing. SQL is always private.')
@allowed(['production', 'development'])
param deploymentProfile string = 'production'

@description('Development only. Explicit public opt-in for services other than SQL, which is always private. Keep false for shared stacks.')
param allowPublicNetworkAccess bool = false

@description('Development only (Refs #2870). True stops SQL server auditing from recording BATCH_COMPLETED_GROUP, leaving successful and failed database authentication; it does not change app business audit, SQL ledger or other controls. The production profile rejects it.')
param demoSqlAuditMinimum bool = false

@description('Development only. False sets a 7 day Key Vault soft delete without purge protection so the name can be purged and reused.')
param keyVaultPurgeProtection bool = true
@description('Development only. Explicit false permits immediate image pulls without quarantine. Production requires true.')
param registryQuarantineEnabled bool = true
@description('CanNotDelete locks on stateful resources. Required for pilot deployments.')
param enableLocks bool = false
@description('Default employee chat model: Terra, chosen after the 2026-12-06 demo model comparison (docs/capstone/pitch/demo-model-selection-2026-12-06.md). gpt-4.1-nano 2025-04-14 is the earlier baseline. Model availability and task evaluation must be checked before activation.')
param chatModelName string = 'gpt-6.1-terra'
@description('Pinned ARM model version, not the combined provider response-model identity.')
param chatModelVersion string = '2026-10-26'
@allowed(['GlobalStandard', 'Standard'])
param chatModelSku string = 'GlobalStandard'
@description('Chat model throughput capacity in thousand tokens per minute, not a monetary spending cap. One is the smallest requested allocation; the demo default is 100.')
@minValue(1)
param chatModelCapacity int = 100
@description('Explicit model override for existing/evaluated stacks. First entry serves standard; second serves capable, or the first serves both when only one is configured. A shared model does not establish capable-tier quality.')
@minLength(1)
param modelDeployments array = [
  {
    name: 'standard'
    model: chatModelName
    version: chatModelVersion
    skuName: chatModelSku
    capacity: chatModelCapacity
  }
]
@description('Region for the Azure SQL server when the primary region is not accepting new SQL servers. The private endpoint stays in the primary VNet.')
param sqlLocation string = location
@description('Retrieval embedding deployment text-embedding-3-small (GlobalStandard), in thousands of tokens per minute; 1500 is 1.5M TPM. 0 creates none. It is not a chat tier and is outside modelCapacityBudget.')
@minValue(0)
param embeddingModelCapacity int = 1500
@description('Region for the model account and deployments. Model SKU availability and quota differ by region, so it is selectable independently of the primary region.')
param aiModelLocation string = location
@description('Optional recorded fallback model region, used only after a new dated region and quota check; it is never deployed automatically. Empty means none is recorded. Must differ from aiModelLocation.')
param aiModelFallbackLocation string = ''
@description('Approved total model capacity units for this environment, checked against the quota record. chatModelCapacity must not exceed it. Explicit modelDeployments overrides are checked against it by infra/scripts/region_quota_preflight.py before deployment.')
@minValue(1)
param modelCapacityBudget int = 100
@description('Map tile URL template for the workbench map (https). Development may use https://tile.openstreetmap.org/{z}/{x}/{y}.png within its usage policy.')
param tileUrl string = ''
param tileAttribution string = ''
@description('Owner-recorded chat privacy references (docs/reference/research/chat-demo-storage-approval-2026-11-01.md). All four refs must be set to send the settings; empty keeps chat storage refused.')
param chatDpiaRef string = ''
param chatLawfulBasisRef string = ''
param chatNoticeRef string = ''
param chatRetentionRef string = ''
@minValue(0)
param chatRetentionDays int = 0
@description('Provision the private ranking-archive Blob container and configure the API with ZF_RANKING_ARCHIVE and ZF_RANKING_BLOB_CONTAINER (Refs #136, #1258). Source definition only: not provisioning, a role grant, WORM enforcement or deployment approval. Default false leaves every existing resource and API setting unchanged.')
param enableRankingArchiveBlob bool = false
@description('Demo-only, default-off opt-in (Refs #136, #1288): start the API with the public fixture simulation lane at ZF_SIM_STORE/ZF_SIM_KEY_FILE under /state/public-simulation, replica-local and VOLATILE (lost on replica replacement or scale to zero), at most one API replica. Requires demoDirectIngress, the development profile, browser authentication, deployed applications and a real API image. Not durable history, live IoT Hub ingestion, a real selected-home reading path, whole-issue acceptance or a deployment approval; it never changes the durable SQL admission, budgets or model settings.')
param enablePublicSimulationLane bool = false
@description('Days ledger digests stay immutable on the ledger-digests Blob container (Refs #115). Must be at least 1 and no shorter than the legal audit retention period once decided; ARM creates an unlocked time-based WORM policy and irreversible locking is an owner action.')
@minValue(1)
param ledgerDigestImmutabilityDays int = 365
@description('Enable container-level versioned immutable storage and WORM policy creation on ledger-digests (Refs #115). Development only may pass false on disposable stacks; production rejects false.')
param ledgerDigestImmutableStorage bool = true
@description('Require locked WORM retention headers during scheduled ledger digest publish and verification on ledgerVerify (Refs #115). Development only may pass false before owner lock; production rejects false.')
param ledgerDigestRequireRetentionLock bool = true
@description('Days ranking archive records stay immutable. 0 (unset) creates no policy: the duration and its approval are a manual prerequisite and no immutable release may be claimed. A positive value creates an unlocked policy; locking is an owner action.')
@minValue(0)
param rankingArchiveImmutabilityDays int = 0
@description('Demo-only chat model activation (Refs #891). Effective only with demoDirectIngress; the exact value approved-2026-11-03 enables it.')
param chatDemoActivation string = ''
param tags object = {}
@description('Owner tag value required by the tagging standard (infra/README.md, Governance controls).')
param ownerTag string = 'Juan Manuel Servera'

var isDev = deploymentProfile == 'development'
var publicAccess = isDev && allowPublicNetworkAccess
var purgeProtection = !isDev || keyVaultPurgeProtection

var prefix = '${workload}-${environmentName}'
var runbookBase = 'https://github.com/jmservera/ama/blob/main/infra/monitoring-runbooks.md'
var applicationPrefix = demoDirectIngress ? '${prefix}-demo' : prefix
var ledgerJobName = demoDirectIngress ? 'job-${applicationPrefix}-audit' : 'job-${applicationPrefix}-ledger-verify'
var unique = take(uniqueString(resourceGroup().id, location, 'v2'), 5)
var compact = replace(prefix, '-', '')
var allTags = union(tags, {
  workload: 'zava-forward-demonstrator'
  environment: environmentName
  'zava-forward-deployment-profile': deploymentProfile
  dataClassification: 'constructed-non-identifying'
  purpose: 'non-production-demonstrator'
  owner: ownerTag
})

var storageBlobDataContributor = 'ba92f5b4-2d11-453d-a403-e96b0029c9fe'
var storageQueueDataContributor = '974c5e8b-45b9-4653-ba55-5f855dd0fb88'
var storageQueueDataSender = 'c6a89b2d-59bc-44d0-9896-0f6e12d7b80a'

var uuidHexCharacters = split('0,1,2,3,4,5,6,7,8,9,a,b,c,d,e,f,-', ',')
var regionSlugCharacters = split('a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,t,u,v,w,x,y,z,0,1,2,3,4,5,6,7,8,9,-', ',')

var normalizedRegionCheck = toLower(trim(regionCheckReference))
var regionCheckWords = split(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(normalizedRegionCheck, '-', ' '), '_', ' '), '/', ' '), '#', ' '), '.', ' '), ':', ' '), ',', ' '), ';', ' '), '(', ' '), ')', ' '), ' ')
var regionCheckIsUuid = length(normalizedRegionCheck) == 36 && empty(reduce(uuidHexCharacters, normalizedRegionCheck, (remaining, digit) => replace(remaining, digit, ''))) && length(split(normalizedRegionCheck, '-')) == 5 && take(skip(normalizedRegionCheck, 8), 1) == '-' && take(skip(normalizedRegionCheck, 13), 1) == '-' && take(skip(normalizedRegionCheck, 18), 1) == '-' && take(skip(normalizedRegionCheck, 23), 1) == '-'
var regionCheckRecorded = !empty(normalizedRegionCheck) && !regionCheckIsUuid && !contains(normalizedRegionCheck, 'placeholder') && !contains(normalizedRegionCheck, 'example.invalid') && !contains(normalizedRegionCheck, 'n/a') && !contains(normalizedRegionCheck, '00000000-0000-0000-0000-000000000000') && !contains(regionCheckWords, 'todo') && !contains(regionCheckWords, 'tbd') && !contains(regionCheckWords, 'assumed') && !contains(regionCheckWords, 'assumption') && !contains(regionCheckWords, 'unverified') && !contains(regionCheckWords, 'pending') && !contains(regionCheckWords, 'unknown') && !contains(regionCheckWords, 'none') && !contains(regionCheckWords, 'na') && !contains(regionCheckWords, 'skip')

var normalizedQuotaCheck = toLower(trim(quotaCheckReference))
var quotaCheckWords = split(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(normalizedQuotaCheck, '-', ' '), '_', ' '), '/', ' '), '#', ' '), '.', ' '), ':', ' '), ',', ' '), ';', ' '), '(', ' '), ')', ' '), ' ')
var quotaCheckIsUuid = length(normalizedQuotaCheck) == 36 && empty(reduce(uuidHexCharacters, normalizedQuotaCheck, (remaining, digit) => replace(remaining, digit, ''))) && length(split(normalizedQuotaCheck, '-')) == 5 && take(skip(normalizedQuotaCheck, 8), 1) == '-' && take(skip(normalizedQuotaCheck, 13), 1) == '-' && take(skip(normalizedQuotaCheck, 18), 1) == '-' && take(skip(normalizedQuotaCheck, 23), 1) == '-'
var quotaCheckRecorded = !empty(normalizedQuotaCheck) && !quotaCheckIsUuid && !contains(normalizedQuotaCheck, 'placeholder') && !contains(normalizedQuotaCheck, 'example.invalid') && !contains(normalizedQuotaCheck, 'n/a') && !contains(normalizedQuotaCheck, '00000000-0000-0000-0000-000000000000') && !contains(quotaCheckWords, 'todo') && !contains(quotaCheckWords, 'tbd') && !contains(quotaCheckWords, 'assumed') && !contains(quotaCheckWords, 'assumption') && !contains(quotaCheckWords, 'unverified') && !contains(quotaCheckWords, 'pending') && !contains(quotaCheckWords, 'unknown') && !contains(quotaCheckWords, 'none') && !contains(quotaCheckWords, 'na') && !contains(quotaCheckWords, 'skip')

var normalizedLocation = toLower(trim(location))
var normalizedSqlLocation = toLower(trim(sqlLocation))
var sqlLocationSegments = split(normalizedSqlLocation, '-')
var sqlLocationIsUuid = length(normalizedSqlLocation) == 36 && empty(reduce(uuidHexCharacters, normalizedSqlLocation, (remaining, digit) => replace(remaining, digit, ''))) && length(sqlLocationSegments) == 5 && take(skip(normalizedSqlLocation, 8), 1) == '-' && take(skip(normalizedSqlLocation, 13), 1) == '-' && take(skip(normalizedSqlLocation, 18), 1) == '-' && take(skip(normalizedSqlLocation, 23), 1) == '-'
var sqlLocationSelected = !empty(normalizedSqlLocation) && sqlLocation == normalizedSqlLocation && length(normalizedSqlLocation) >= 3 && !sqlLocationIsUuid && contains('abcdefghijklmnopqrstuvwxyz', take(normalizedSqlLocation, 1)) && !contains(sqlLocationSegments, '') && empty(reduce(regionSlugCharacters, normalizedSqlLocation, (remaining, digit) => replace(remaining, digit, ''))) && !contains(normalizedSqlLocation, 'placeholder') && !contains(sqlLocationSegments, 'todo') && !contains(sqlLocationSegments, 'tbd') && !contains(sqlLocationSegments, 'assumed') && !contains(sqlLocationSegments, 'assumption') && !contains(sqlLocationSegments, 'unverified') && !contains(sqlLocationSegments, 'pending') && !contains(sqlLocationSegments, 'unknown') && !contains(sqlLocationSegments, 'none') && !contains(sqlLocationSegments, 'na') && !contains(sqlLocationSegments, 'skip')

module guard 'modules/guard.bicep' = {
  name: 'parameter-guard'
  params: {
    resourceGroupMustBeAma: resourceGroup().name == 'ama' ? 'ok' : ''
    primaryLocationMustBeUKSouth: location == 'uksouth' ? 'ok' : ''
    productionProfileForbidsPublicNetworkAccess: isDev || !allowPublicNetworkAccess ? 'ok' : ''
    sqlAuditMinimumRequiresDevelopmentProfile: !demoSqlAuditMinimum || isDev ? 'ok' : ''
    productionProfileRequiresKeyVaultPurgeProtection: isDev || keyVaultPurgeProtection ? 'ok' : ''
    productionProfileRequiresRegistryQuarantine: isDev || registryQuarantineEnabled ? 'ok' : ''
    productionProfileRequiresImmutableLedgerDigests: isDev || (ledgerDigestImmutableStorage && ledgerDigestRequireRetentionLock && ledgerDigestImmutabilityDays >= 365) ? 'ok' : ''
    publicMonitoringQueriesRequireDevelopmentProfile: !allowPublicMonitoringQueries || isDev ? 'ok' : ''
    publicFoundryAccessRequiresDevelopmentProfile: !allowPublicFoundryAccess || isDev ? 'ok' : ''
    regionCheckMustBeRecorded: regionCheckRecorded ? 'ok' : ''
    quotaCheckMustBeRecorded: quotaCheckRecorded ? 'ok' : ''
    deploymentLocationsMustBeSelected: !empty(normalizedLocation) && location == normalizedLocation && sqlLocationSelected && !empty(aiModelLocation) ? 'ok' : ''
    aiFallbackLocationMustDiffer: empty(aiModelFallbackLocation) || aiModelFallbackLocation != aiModelLocation ? 'ok' : ''
    modelCapacityMustFitBudget: chatModelCapacity <= modelCapacityBudget ? 'ok' : ''
    publicEdgeRequiresProductionProfile: !enablePublicEdge || (!isDev && !allowPublicNetworkAccess) ? 'ok' : ''
    pilotRequiresProductionProfile: environmentName != 'pilot' || (!isDev && !allowPublicNetworkAccess) ? 'ok' : ''
    pilotRequiresLocks: environmentName != 'pilot' || enableLocks ? 'ok' : ''
    publicEdgeRequiresApplications: !enablePublicEdge || deployApplications ? 'ok' : ''
    sharePointEvidenceStoreRequiresSiteId: evidenceStore != 'sharepoint' || !empty(sharePointSiteId) ? 'ok' : ''
    tokenStoreReadyRequiresTokenStore: !entraTokenStoreReady || enableEntraTokenStore ? 'ok' : ''
    entraRoleMapRequiresEntraClientId: empty(entraRoleMap) || !empty(entraClientId) ? 'ok' : ''
    bearerOnlyRequiresAudience: !entraBearerOnly || (!empty(entraClientId) && !enableEntraTokenStore && !entraTokenStoreReady) ? 'ok' : ''
    demoRequiresDevelopmentProfile: !demoDirectIngress || isDev ? 'ok' : ''
    demoForbidsPublicEdge: !demoDirectIngress || !enablePublicEdge ? 'ok' : ''
    demoRequiresPrivateBackingServices: !demoDirectIngress || !allowPublicNetworkAccess ? 'ok' : ''
    demoRequiresBrowserAuthentication: !demoDirectIngress || !deployApplications || (!empty(entraClientId) && !entraBearerOnly) ? 'ok' : ''
    appCredentialRequiresDirectDemo: entraCredentialStore != 'app' || (demoDirectIngress && !entraBearerOnly && !empty(entraClientId)) ? 'ok' : ''
    appCredentialBlocksApplicationDeployment: entraCredentialStore != 'app' || !deployApplications ? 'ok' : ''
    publicSimulationRequiresDirectDemo: !enablePublicSimulationLane || (demoDirectIngress && isDev) ? 'ok' : ''
    publicSimulationRequiresBrowserAuthentication: !enablePublicSimulationLane || (!empty(entraClientId) && !entraBearerOnly) ? 'ok' : ''
    publicSimulationRequiresApplications: !enablePublicSimulationLane || deployApplications ? 'ok' : ''
    publicSimulationRequiresRealApiImage: !enablePublicSimulationLane || !contains(apiImage, 'k8se/quickstart') ? 'ok' : ''
    singleEnvironmentRequiresDirectDemo: !demoSingleEnvironment || (demoDirectIngress && isDev && !enablePublicEdge && !allowPublicNetworkAccess) ? 'ok' : ''
    publicSimulationRequiresSingleReplica: !enablePublicSimulationLane || apiMinReplicas <= 1 ? 'ok' : ''
    pilotRankingArchiveRequiresConfiguredRetention: environmentName != 'pilot' || !enableRankingArchiveBlob || rankingArchiveImmutabilityDays > 0 ? 'ok' : ''
    dtuTierRequiresDevelopmentProfile: sqlTier != 'dtu' || isDev ? 'ok' : ''
    serverlessAutoPauseDelayMustBeSupported: sqlTier != 'serverless' || sqlAutoPauseDelayMinutes == -1 || (sqlAutoPauseDelayMinutes >= 15 && sqlAutoPauseDelayMinutes <= 10080) ? 'ok' : ''
  }
}

module identity 'modules/identity.bicep' = {
  name: 'identity'
  dependsOn: [guard]
  params: { prefix: prefix, location: location, tags: allTags, separateInternalIdentity: demoSingleEnvironment }
}

module network 'modules/network.bicep' = {
  name: 'network'
  dependsOn: [guard]
  params: { prefix: prefix, location: location, tags: allTags, demoDirectIngress: demoDirectIngress }
}

module monitoring 'modules/monitoring.bicep' = {
  name: 'monitoring'
  dependsOn: [guard]
  params: {
    allowPublicNetworkAccess: publicAccess
    allowPublicQueries: allowPublicMonitoringQueries
    retentionInDays: isDev ? 31 : 90
    ordinaryTableRetentionDays: isDev ? 31 : 90
    prefix: prefix
    location: location
    tags: allTags
    alertEmail: alertEmail
    teamsWebhookUrl: teamsWebhookUrl
    peSubnetId: network.outputs.peSubnetId
    zoneIds: network.outputs.zoneIds
  }
}

module keyvault 'modules/keyvault.bicep' = {
  name: 'keyvault'
  dependsOn: [guard]
  params: {
    allowPublicNetworkAccess: publicAccess
    purgeProtection: purgeProtection
    name: 'kv-${compact}-${unique}'
    location: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    actionGroupId: monitoring.outputs.actionGroupId
    peSubnetId: network.outputs.peSubnetId
    zoneId: network.outputs.zoneIds.vault
    secretsUserPrincipalIds: [identity.outputs.principalIds.api]
    enableLock: enableLocks
  }
}

module storage 'modules/storage.bicep' = {
  name: 'storage'
  dependsOn: [guard]
  params: {
    allowPublicNetworkAccess: publicAccess
    name: 'st${compact}${unique}'
    location: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    peSubnetId: network.outputs.peSubnetId
    zoneIds: network.outputs.zoneIds
    enableLock: enableLocks
    zoneRedundant: zoneRedundant
    ledgerDigestImmutabilityDays: ledgerDigestImmutabilityDays
    ledgerDigestImmutableStorage: ledgerDigestImmutableStorage
    enableRankingArchive: enableRankingArchiveBlob
    rankingArchiveImmutabilityDays: rankingArchiveImmutabilityDays
    roleAssignments: concat([
      { principalId: identity.outputs.principalIds.api, roleDefinitionId: storageBlobDataContributor, scope: 'blob' }
      { principalId: identity.outputs.principalIds.api, roleDefinitionId: storageQueueDataSender, scope: 'queue' }
      { principalId: identity.outputs.principalIds.import, roleDefinitionId: storageBlobDataContributor, scope: 'blob' }
      { principalId: identity.outputs.principalIds.import, roleDefinitionId: storageQueueDataContributor, scope: 'queue' }
      { principalId: identity.outputs.principalIds.orchestrator, roleDefinitionId: storageQueueDataSender, scope: 'queue' }
      { principalId: identity.outputs.principalIds.agents, roleDefinitionId: storageQueueDataContributor, scope: 'queue' }
    ], demoSingleEnvironment ? [
      { principalId: identity.outputs.principalIds.internal, roleDefinitionId: storageBlobDataContributor, scope: 'blob' }
    ] : [])
  }
}

module registry 'modules/registry.bicep' = {
  name: 'registry'
  dependsOn: [guard]
  params: {
    allowPublicNetworkAccess: publicAccess
    quarantine: registryQuarantineEnabled
    name: 'cr${compact}${unique}'
    location: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    peSubnetId: network.outputs.peSubnetId
    zoneId: network.outputs.zoneIds.acr
    zoneRedundant: zoneRedundant
    pullPrincipalIds: concat([
      identity.outputs.principalIds.api
      identity.outputs.principalIds.agents
      identity.outputs.principalIds.orchestrator
      identity.outputs.principalIds.import
    ], demoSingleEnvironment ? [identity.outputs.principalIds.internal] : [])
  }
}

module sql 'modules/sql.bicep' = {
  name: 'sql'
  dependsOn: [guard]
  params: {
    name: 'sql-${prefix}-${unique}'
    databaseName: 'retrofit'
    location: sqlLocation
    endpointLocation: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    peSubnetId: network.outputs.peSubnetId
    zoneId: network.outputs.zoneIds.sql
    entraAdminGroupName: sqlAdminGroupName
    entraAdminGroupObjectId: sqlAdminGroupObjectId
    entraAdminPrincipalType: sqlAdminPrincipalType
    auditBatchCompleted: !demoSqlAuditMinimum
    enableLock: enableLocks
    zoneRedundant: zoneRedundant
    sqlTier: sqlTier
    maxVCores: sqlVCores
    autoPauseDelayMinutes: sqlAutoPauseDelayMinutes
    backupStorageRedundancy: sqlBackupStorageRedundancy
    backupRetentionDays: sqlBackupRetentionDays
  }
}

module foundry 'modules/foundry.bicep' = {
  name: 'foundry'
  dependsOn: [guard]
  params: {
    allowPublicNetworkAccess: publicAccess || allowPublicFoundryAccess
    name: 'aif-${prefix}-${unique}'
    projectName: 'zava-forward-agents'
    location: aiModelLocation
    endpointLocation: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    appInsightsName: monitoring.outputs.appInsightsName
    appInsightsConnectionName: foundryAppInsightsConnectionName
    telemetryPublisherPrincipalIds: enableAgentTelemetry && deployApplications
      ? concat([identity.outputs.principalIds.api], deployBackgroundWorkloads ? [identity.outputs.principalIds.agents] : [])
      : []
    peSubnetId: network.outputs.peSubnetId
    zoneIds: network.outputs.zoneIds
    userPrincipalIds: enableApiAi
      ? [identity.outputs.principalIds.agents, identity.outputs.principalIds.api]
      : [identity.outputs.principalIds.agents]
    deployments: modelDeployments
    embeddingCapacity: embeddingModelCapacity
  }
}

module iotHub 'modules/iothub.bicep' = {
  name: 'iothub'
  dependsOn: [guard]
  params: {
    allowPublicNetworkAccess: publicAccess
    name: 'iot-${prefix}-${unique}'
    location: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    peSubnetId: network.outputs.peSubnetId
    zoneIds: network.outputs.zoneIds
    consumerPrincipalId: identity.outputs.principalIds.api
    skuName: iotHubSku
    unitCount: iotHubUnits
    retentionDays: iotHubRetentionDays
    monthlyCostEstimate: iotHubMonthlyCost
    routingReady: iotHubRoutingReady
    alertEmail: alertEmail
    budgetStartDate: budgetStartDate
  }
}

module apps 'modules/containerapps.bicep' = if (deployApplications || deployEnvironmentOnly) {
  name: 'containerapps'
  dependsOn: [guard]
  params: {
    allowPublicNetworkAccess: publicAccess
    behindPublicEdge: enablePublicEdge
    demoDirectIngress: demoDirectIngress
    enablePublicSimulationLane: enablePublicSimulationLane
    prefix: applicationPrefix
    location: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    infrastructureSubnetId: demoDirectIngress ? network.outputs.demoAcaSubnetId : network.outputs.acaSubnetId
    vnetId: network.outputs.vnetId
    identityIds: identity.outputs.ids
    identityClientIds: identity.outputs.clientIds
    registryServer: registry.outputs.loginServer
    appInsightsConnectionString: monitoring.outputs.appInsightsConnectionString
    enableAgentTelemetry: enableAgentTelemetry
    telemetryEnvironment: environmentName == 'test' ? 'test' : (isDev ? 'development' : 'production')
    sqlServerFqdn: sql.outputs.fqdn
    sqlDatabaseName: sql.outputs.databaseName
    storageAccountName: storage.outputs.name
    foundryEndpoint: foundry.outputs.endpoint
    openAiEndpoint: foundry.outputs.openAiEndpoint
    foundryProjectName: foundry.outputs.projectName
    foundryProjectResourceId: foundry.outputs.projectId
    modelDeploymentNames: foundry.outputs.modelDeploymentNames
    modelVersions: foundry.outputs.modelVersions
    keyVaultUri: 'https://${keyvault.outputs.name}${environment().suffixes.keyvaultDns}'
    entraClientId: entraClientId
    entraClientSecretName: entraClientSecretName
    entraCredentialStore: entraCredentialStore
    deployWorkloads: deployApplications
    apiMinReplicas: apiMinReplicas
    deployBackgroundWorkloads: deployBackgroundWorkloads
    entraBearerOnly: entraBearerOnly
    entraRoleMap: entraRoleMap
    tokenStoreReady: enableEntraTokenStore && entraTokenStoreReady
    tokenStoreAccountName: enableEntraTokenStore ? authTokenStore!.outputs.accountName : ''
    tokenMaintenanceIdentityId: enableEntraTokenStore ? authTokenStore!.outputs.identityId : ''
    tokenMaintenanceClientId: enableEntraTokenStore ? authTokenStore!.outputs.identityClientId : ''
    tileUrl: tileUrl
    tileAttribution: tileAttribution
    chatDpiaRef: chatDpiaRef
    chatLawfulBasisRef: chatLawfulBasisRef
    chatNoticeRef: chatNoticeRef
    chatRetentionRef: chatRetentionRef
    chatRetentionDays: chatRetentionDays
    chatDemoActivation: chatDemoActivation
    zoneRedundant: zoneRedundant
    evidenceStore: evidenceStore
    sharePointSiteId: sharePointSiteId
    ledgerDigestContainer: storage.outputs.ledgerDigestContainer
    ledgerDigestRequireRetentionLock: ledgerDigestRequireRetentionLock
    ledgerDigestMinRetentionDays: ledgerDigestImmutabilityDays
    rankingArchiveContainer: storage.outputs.rankingArchiveContainer
    apiImage: apiImage
    enableApiAi: enableApiAi
    agentImage: agentImage
    orchestratorImage: empty(orchestratorImage) ? 'mcr.microsoft.com/k8se/quickstart:latest' : orchestratorImage
    importImage: importImage
  }

}

module edge 'modules/edge.bicep' = if (enablePublicEdge) {
  name: 'edge'
  dependsOn: [guard]
  params: {
    prefix: prefix
    tags: allTags
    environmentId: apps!.outputs.environmentId
    originHostName: apps!.outputs.apiFqdn
    privateLinkLocation: location
    customDomain: edgeCustomDomain
    wafMode: edgeWafMode
    workspaceId: monitoring.outputs.workspaceId
  }
}

module authTokenStore 'modules/authTokenStore.bicep' = if (enableEntraTokenStore) {
  name: 'auth-token-store'
  dependsOn: [guard]
  params: {
    name: 'st${take(compact, 13)}auth${unique}'
    prefix: prefix
    location: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    peSubnetId: network.outputs.peSubnetId
    blobZoneId: network.outputs.zoneIds.blob
    keyVaultName: keyvault.outputs.name
    registryName: first(split(registry.outputs.loginServer, '.'))
    allowPublicNetworkAccess: publicAccess
    zoneRedundant: zoneRedundant
  }
}

resource agentThrottle 'Microsoft.Insights/metricAlerts@2018-03-01' = {
  name: 'alert-${prefix}-foundry-throttle'
  location: 'global'
  tags: allTags
  properties: {
    description: 'Foundry client errors above threshold. Owner: Digital service owner (proposed role, actual appointment pending). Runbook: ${runbookBase}#foundry-client-errors.'
    severity: 2
    enabled: true
    scopes: [foundry.outputs.id]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT15M'
    criteria: {
      'odata.type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria'
      allOf: [
        {
          name: 'throttled'
          metricName: 'ClientErrors'
          operator: 'GreaterThan'
          threshold: 20
          timeAggregation: 'Total'
          criterionType: 'StaticThresholdCriterion'
        }
      ]
    }
    actions: [{ actionGroupId: monitoring.outputs.actionGroupId }]
  }
}

resource sqlCpu 'Microsoft.Insights/metricAlerts@2018-03-01' = {
  name: 'alert-${prefix}-sql-cpu'
  location: 'global'
  tags: allTags
  properties: {
    description: 'SQL CPU above threshold. Owner: Digital service owner (proposed role, actual appointment pending). Runbook: ${runbookBase}#sql-cpu.'
    severity: 3
    enabled: true
    scopes: [resourceId('Microsoft.Sql/servers/databases', 'sql-${prefix}-${unique}', 'retrofit')]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT15M'
    criteria: {
      'odata.type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria'
      allOf: [
        {
          name: 'cpu'
          metricName: 'cpu_percent'
          operator: 'GreaterThan'
          threshold: 85
          timeAggregation: 'Average'
          criterionType: 'StaticThresholdCriterion'
        }
      ]
    }
    actions: [{ actionGroupId: monitoring.outputs.actionGroupId }]
  }
  dependsOn: [sql]
}

resource sqlDtu 'Microsoft.Insights/metricAlerts@2018-03-01' = if (sqlTier == 'dtu') {
  name: 'alert-${prefix}-sql-dtu'
  location: 'global'
  tags: allTags
  properties: {
    description: 'SQL DTU consumption above threshold. Owner: Digital service owner (proposed role, actual appointment pending). Runbook: ${runbookBase}#sql-dtu.'
    severity: 3
    enabled: true
    scopes: [resourceId('Microsoft.Sql/servers/databases', 'sql-${prefix}-${unique}', 'retrofit')]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT15M'
    criteria: {
      'odata.type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria'
      allOf: [
        {
          name: 'dtu'
          metricName: 'dtu_consumption_percent'
          operator: 'GreaterThan'
          threshold: 80
          timeAggregation: 'Average'
          criterionType: 'StaticThresholdCriterion'
        }
      ]
    }
    actions: [{ actionGroupId: monitoring.outputs.actionGroupId }]
  }
  dependsOn: [sql]
}

resource apiErrors 'Microsoft.Insights/metricAlerts@2018-03-01' = if (deployApplications) {
  name: 'alert-${applicationPrefix}-api-5xx'
  location: 'global'
  tags: allTags
  properties: {
    description: 'API 5xx responses above threshold. Owner: Digital service owner (proposed role, actual appointment pending). Runbook: ${runbookBase}#api-errors.'
    severity: 2
    enabled: true
    scopes: [apps!.outputs.apiId]
    evaluationFrequency: 'PT1M'
    windowSize: 'PT5M'
    criteria: {
      'odata.type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria'
      allOf: [
        {
          name: 'server-errors'
          metricName: 'Requests'
          dimensions: [{ name: 'statusCodeCategory', operator: 'Include', values: ['5xx'] }]
          operator: 'GreaterThan'
          threshold: 5
          timeAggregation: 'Total'
          criterionType: 'StaticThresholdCriterion'
        }
      ]
    }
    actions: [{ actionGroupId: monitoring.outputs.actionGroupId }]
  }
}

resource apiRestarts 'Microsoft.Insights/metricAlerts@2018-03-01' = if (deployApplications) {
  name: 'alert-${applicationPrefix}-api-restarts'
  location: 'global'
  tags: allTags
  properties: {
    description: 'API container restarts above threshold. Owner: Digital service owner (proposed role, actual appointment pending). Runbook: ${runbookBase}#api-restarts.'
    severity: 3
    enabled: true
    scopes: [apps!.outputs.apiId]
    evaluationFrequency: 'PT5M'
    windowSize: 'PT15M'
    criteria: {
      'odata.type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria'
      allOf: [
        {
          name: 'restarts'
          metricName: 'RestartCount'
          operator: 'GreaterThan'
          threshold: 3
          timeAggregation: 'Total'
          criterionType: 'StaticThresholdCriterion'
        }
      ]
    }
    actions: [{ actionGroupId: monitoring.outputs.actionGroupId }]
  }
}

resource ledgerDigestMismatch 'Microsoft.Insights/scheduledQueryRules@2023-03-15-preview' = if (deployApplications && deployBackgroundWorkloads) {
  name: 'alert-${applicationPrefix}-ledger-digest-mismatch'
  location: location
  tags: allTags
  properties: {
    displayName: 'Ledger does not match the immutable digests'
    description: 'The scheduled ledger verification job reported LEDGER_DIGEST_ALERT, or the job run failed. Owner: Digital service owner (proposed role, actual appointment pending). Runbook: ${runbookBase}#ledger-digest-mismatch.'
    severity: 1
    enabled: true
    scopes: [monitoring.outputs.workspaceId]
    evaluationFrequency: 'PT1H'
    windowSize: 'PT1H'
    criteria: {
      allOf: [
        {
          query: 'ContainerAppConsoleLogs | where JobName startswith "${ledgerJobName}" and Log has "LEDGER_DIGEST_ALERT"'
          timeAggregation: 'Count'
          operator: 'GreaterThan'
          threshold: 0
          failingPeriods: { numberOfEvaluationPeriods: 1, minFailingPeriodsToAlert: 1 }
        }
      ]
    }
    actions: { actionGroups: [monitoring.outputs.actionGroupId] }
  }
}

resource ledgerVerifyMissing 'Microsoft.Insights/scheduledQueryRules@2023-03-15-preview' = if (deployApplications && deployBackgroundWorkloads) {
  name: 'alert-${applicationPrefix}-ledger-verify-missing'
  location: location
  tags: allTags
  properties: {
    displayName: 'Ledger verification did not report success'
    description: 'No LEDGER_DIGEST_OK line from the daily verification job in 26 hours: the job failed to start or run, or logs are missing. Table names are unconfirmed until checked in the deployed workspace. Owner: Digital service owner (proposed role, actual appointment pending). Runbook: ${runbookBase}#ledger-verify-missing.'
    severity: 1
    enabled: true
    scopes: [monitoring.outputs.workspaceId]
    evaluationFrequency: 'PT1H'
    windowSize: 'P1D'
    overrideQueryTimeRange: 'PT48H'
    criteria: {
      allOf: [
        {
          query: 'ContainerAppConsoleLogs | where JobName startswith "${ledgerJobName}" and Log has "LEDGER_DIGEST_OK" | where TimeGenerated > ago(26h)'
          timeAggregation: 'Count'
          operator: 'LessThan'
          threshold: 1
          failingPeriods: { numberOfEvaluationPeriods: 1, minFailingPeriodsToAlert: 1 }
        }
      ]
    }
    actions: { actionGroups: [monitoring.outputs.actionGroupId] }
  }
}

module operationalMonitoring 'modules/operationalMonitoring.bicep' = {
  name: 'operational-monitoring'
  dependsOn: [guard, apps]
  params: {
    prefix: prefix
    location: location
    tags: allTags
    workspaceId: monitoring.outputs.workspaceId
    appInsightsId: monitoring.outputs.appInsightsId
    actionGroupId: monitoring.outputs.actionGroupId
    iotHubId: iotHub.outputs.id
    jobNames: deployApplications && deployBackgroundWorkloads ? concat([
      demoDirectIngress ? 'job-${applicationPrefix}-orch' : 'job-${applicationPrefix}-orchestrator'
      ledgerJobName
      demoDirectIngress ? 'job-${applicationPrefix}-load' : 'job-${applicationPrefix}-import'
    ], enableRankingArchiveBlob ? [
      demoDirectIngress ? 'job-${applicationPrefix}-rank' : 'job-${applicationPrefix}-rank-publish'
    ] : [], enableEntraTokenStore ? [
      demoDirectIngress ? 'job-${applicationPrefix}-auth' : 'job-${applicationPrefix}-auth-renewal'
    ] : []) : []
    monthlyBudget: monthlyBudget
    budgetName: budget.name
    storageAccountId: storage.outputs.id
    enablePoisonQueueAlerts: enablePoisonQueueAlertCandidate
    enableAiLimitAlerts: enableAiLimitAlertCandidate
    enableCandidateAlerts: enableCandidateMonitoringAlerts
    approvalReference: monitoringApprovalReference
  }
}

resource budget 'Microsoft.Consumption/budgets@2023-05-01' = {
  name: 'budget-${prefix}'
  dependsOn: [guard]
  properties: {
    category: 'Cost'
    amount: monthlyBudget
    timeGrain: 'Monthly'
    timePeriod: { startDate: budgetStartDate }
    notifications: {
      actual80: {
        enabled: true
        operator: 'GreaterThan'
        threshold: 80
        thresholdType: 'Actual'
        contactEmails: [alertEmail]
      }
      forecast100: {
        enabled: true
        operator: 'GreaterThan'
        threshold: 100
        thresholdType: 'Forecasted'
        contactEmails: [alertEmail]
      }
    }
  }
}

output apiInternalFqdn string = deployApplications ? apps!.outputs.apiFqdn : ''
output containerRegistry string = registry.outputs.loginServer
output sqlServer string = sql.outputs.fqdn
output keyVaultName string = keyvault.outputs.name
output iotHubName string = iotHub.outputs.name
output iotHubConsumerGroup string = iotHub.outputs.consumerGroup
output iotHubEventHubNamespaceFqdn string = iotHub.outputs.eventHubNamespaceFqdn
output iotHubEventHubName string = iotHub.outputs.eventHubCompatibleName
output iotHubRoutingEnabled bool = iotHub.outputs.routingEnabled
output foundryEndpoint string = foundry.outputs.endpoint
@description('Nonempty only for deployed AI-enabled apps with telemetry. The deployment CLI initializes external-agent metadata, never hosted runtimes.')
output foundryExternalAgentProjectEndpoint string = enableAgentTelemetry && enableApiAi && deployApplications
  ? 'https://aif-${prefix}-${unique}.services.ai.azure.com/api/projects/${foundry.outputs.projectName}'
  : ''
output identityPrincipalIds object = identity.outputs.principalIds
output logAnalyticsWorkspace string = monitoring.outputs.workspaceName
output operationsWorkbookId string = operationalMonitoring.outputs.workbookId
output publicEdgeHostName string = enablePublicEdge ? edge!.outputs.publicHostName : ''
output entraRedirectUri string = enablePublicEdge ? edge!.outputs.entraRedirectUri : ''
