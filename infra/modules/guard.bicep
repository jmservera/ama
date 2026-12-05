// Parameter guard (the outputs only reference the parameters). Each minLength constraint fails template validation, before
// any resource changes, with a message that names the unsupported combination.
@minLength(1)
@description('Must not be empty. Empty means the target resource group is not ama; never create or delete a resource group for this stack.')
param resourceGroupMustBeAma string

@minLength(1)
@description('Must not be empty. Empty means the primary location is not uksouth. Independently selected SQL and global service locations are unchanged.')
param primaryLocationMustBeUKSouth string

@minLength(1)
@description('Must not be empty. Empty means the production profile was combined with allowPublicNetworkAccess=true; use deploymentProfile=development for a reachable throwaway stack.')
param productionProfileForbidsPublicNetworkAccess string

@minLength(1)
@description('Must not be empty. Empty means the production profile was combined with demoSqlAuditMinimum=true; SQL audit minimisation is development only.')
param sqlAuditMinimumRequiresDevelopmentProfile string

@minLength(1)
@description('Must not be empty. Empty means the production profile was combined with keyVaultPurgeProtection=false.')
param productionProfileRequiresKeyVaultPurgeProtection string

@minLength(1)
@description('Must not be empty. Empty means production was combined with registryQuarantineEnabled=false.')
param productionProfileRequiresRegistryQuarantine string

@minLength(1)
@description('Must not be empty. Empty means the production profile was combined with a mutable, unlocked, or sub-365-day ledger-digests container configuration.')
param productionProfileRequiresImmutableLedgerDigests string

@minLength(1)
@description('Must not be empty. Empty means authenticated public monitoring queries were enabled outside the development profile.')
param publicMonitoringQueriesRequireDevelopmentProfile string

@minLength(1)
@description('Must not be empty. Empty means public Foundry demo access was enabled outside the development profile.')
param publicFoundryAccessRequiresDevelopmentProfile string

@minLength(1)
@description('Must not be empty. Empty means regionCheckReference is missing, placeholder/assumption text, or a raw identifier; record a dated capability check for the selected regions first.')
param regionCheckMustBeRecorded string

@minLength(1)
@description('Must not be empty. Empty means quotaCheckReference is missing, placeholder/assumption text, or a raw identifier; record a dated quota check for the selected configuration first.')
param quotaCheckMustBeRecorded string

@minLength(1)
@description('Must not be empty. Empty means location or sqlLocation is missing, malformed, or still an unresolved owner placeholder.')
param deploymentLocationsMustBeSelected string

@minLength(1)
@description('Must not be empty. Empty means evidenceStore=sharepoint without sharePointSiteId.')
param sharePointEvidenceStoreRequiresSiteId string

@minLength(1)
@description('Must not be empty. Empty means entraTokenStoreReady=true without enableEntraTokenStore=true.')
param tokenStoreReadyRequiresTokenStore string

@minLength(1)
@description('Must not be empty. Empty means entraRoleMap was set without entraClientId.')
param entraRoleMapRequiresEntraClientId string

@minLength(1)
@description('Must not be empty. Empty means bearer-only authentication lacks entraClientId or enables delegated token storage.')
param bearerOnlyRequiresAudience string

@minLength(1)
@description('Must not be empty. Empty means enablePublicEdge=true in the development profile or with allowPublicNetworkAccess=true; the edge needs the internal production environment.')
param publicEdgeRequiresProductionProfile string

@minLength(1)
@description('Must not be empty. Empty means enablePublicEdge=true without deployApplications=true.')
param publicEdgeRequiresApplications string

@minLength(1)
@description('Must not be empty. Empty means environmentName=pilot with the development profile or allowPublicNetworkAccess=true; the pilot keeps every isolation control.')
param pilotRequiresProductionProfile string

@minLength(1)
@description('Must not be empty. Empty means environmentName=pilot with enableLocks=false; pilot stateful resources require CanNotDelete locks.')
param pilotRequiresLocks string

@minLength(1)
@description('Must not be empty. Empty means demoDirectIngress=true without deploymentProfile=development; direct demo ingress is never a production override.')
param demoRequiresDevelopmentProfile string

@minLength(1)
@description('Must not be empty. Empty means demoDirectIngress=true with enablePublicEdge=true; select exactly one ingress mode.')
param demoForbidsPublicEdge string

@minLength(1)
@description('Must not be empty. Empty means demoDirectIngress=true with allowPublicNetworkAccess=true; demo backing services must remain private.')
param demoRequiresPrivateBackingServices string

@minLength(1)
@description('Must not be empty. Empty means demo applications lack entraClientId or use entraBearerOnly=true; shared demos require browser authentication. Environment-only staging may omit the audience.')
param demoRequiresBrowserAuthentication string

@minLength(1)
@description('Must not be empty. Empty means app-local browser credentials were selected outside the authenticated direct-ingress demo.')
param appCredentialRequiresDirectDemo string

@minLength(1)
@description('Must not be empty. Empty means app-local credentials would be overwritten by an application deployment; choose deployApplications=false or perform an authorized migration to Key Vault first.')
param appCredentialBlocksApplicationDeployment string

@minLength(1)
@description('Must not be empty. Empty means sqlTier=dtu outside the development profile; the Standard S0 tier is a cost-capped demo choice, not a production or pilot tier.')
param dtuTierRequiresDevelopmentProfile string

@minLength(1)
@description('Must not be empty. Empty means sqlTier=serverless with an auto-pause delay other than -1 or 15 to 10080 minutes, which Azure SQL General Purpose serverless rejects at database deployment.')
param serverlessAutoPauseDelayMustBeSupported string

@minLength(1)
@description('Must not be empty. Empty means environmentName=pilot enabled the ranking archive Blob container without a positive rankingArchiveImmutabilityDays; configure a duration first. This checks only that a duration is set, not that it is approved or locked.')
param pilotRankingArchiveRequiresConfiguredRetention string

@minLength(1)
@description('Must not be empty. Empty means enablePublicSimulationLane=true outside demoDirectIngress with deploymentProfile=development.')
param publicSimulationRequiresDirectDemo string

@minLength(1)
@description('Must not be empty. Empty means enablePublicSimulationLane=true without entraClientId or with entraBearerOnly=true; the lane needs the browser-authenticated demo.')
param publicSimulationRequiresBrowserAuthentication string

@minLength(1)
@description('Must not be empty. Empty means enablePublicSimulationLane=true with deployApplications=false; there is no API to bind.')
param publicSimulationRequiresApplications string

@minLength(1)
@description('Must not be empty. Empty means enablePublicSimulationLane=true with the placeholder apiImage; supply the real API image built from src/api/Dockerfile.')
param publicSimulationRequiresRealApiImage string

@minLength(1)
@description('Must not be empty. Empty means enablePublicSimulationLane=true with apiMinReplicas above 1; the volatile replica-local lane allows at most one replica.')
param publicSimulationRequiresSingleReplica string

@minLength(1)
@description('Must not be empty. Empty means demoSingleEnvironment=true without demoDirectIngress and the development profile, or with Front Door or public backing-service access enabled; the single external environment is a demo-only profile.')
param singleEnvironmentRequiresDirectDemo string

output checked array = [
  resourceGroupMustBeAma
  primaryLocationMustBeUKSouth
  pilotRequiresProductionProfile
  pilotRequiresLocks
  publicEdgeRequiresProductionProfile
  publicEdgeRequiresApplications
  productionProfileForbidsPublicNetworkAccess
  sqlAuditMinimumRequiresDevelopmentProfile
  productionProfileRequiresKeyVaultPurgeProtection
  productionProfileRequiresRegistryQuarantine
  productionProfileRequiresImmutableLedgerDigests
  publicMonitoringQueriesRequireDevelopmentProfile
  publicFoundryAccessRequiresDevelopmentProfile
  regionCheckMustBeRecorded
  quotaCheckMustBeRecorded
  deploymentLocationsMustBeSelected
  aiFallbackLocationMustDiffer
  modelCapacityMustFitBudget
  sharePointEvidenceStoreRequiresSiteId
  tokenStoreReadyRequiresTokenStore
  entraRoleMapRequiresEntraClientId
  bearerOnlyRequiresAudience
  demoRequiresDevelopmentProfile
  demoForbidsPublicEdge
  demoRequiresPrivateBackingServices
  demoRequiresBrowserAuthentication
  appCredentialRequiresDirectDemo
  appCredentialBlocksApplicationDeployment
  dtuTierRequiresDevelopmentProfile
  serverlessAutoPauseDelayMustBeSupported
  pilotRankingArchiveRequiresConfiguredRetention
  publicSimulationRequiresDirectDemo
  publicSimulationRequiresBrowserAuthentication
  publicSimulationRequiresApplications
  publicSimulationRequiresRealApiImage
  publicSimulationRequiresSingleReplica
  singleEnvironmentRequiresDirectDemo
]

@minLength(1)
@description('Must not be empty. Empty means the fallback model region equals the primary model region; a fallback must be a different region.')
param aiFallbackLocationMustDiffer string

@minLength(1)
@description('Must not be empty. Empty means the chatModelCapacity exceeds modelCapacityBudget; record a new quota check before raising the budget.')
param modelCapacityMustFitBudget string
