using './main.bicep'

// DEV: private synthetic development. Every production-default relaxation is explicit.
// PLACEHOLDER values (example.invalid, all-zero GUID) must be replaced before deployment. No secrets belong here.
param workload = 'forward'
param environmentName = 'dev'
param location = 'uksouth'
param sqlLocation = 'uksouth'
param aiModelLocation = 'uksouth'
param aiModelFallbackLocation = '' // PLACEHOLDER: optional fallback; set only with a dated region and quota check
param modelCapacityBudget = 100 // approved model capacity units; must cover modelDeployments and match the quota record
param regionCheckReference = '' // PLACEHOLDER: dated capability-check reference; historical success is not approval
param quotaCheckReference = '' // PLACEHOLDER: dated quota-check reference for the selected configuration
param alertEmail = 'platform-alerts@example.invalid' // PLACEHOLDER
param sqlAdminGroupName = 'sg-zava-forward-sql-admins' // PLACEHOLDER
param sqlAdminGroupObjectId = '00000000-0000-0000-0000-000000000000' // PLACEHOLDER
param entraClientId = '' // PLACEHOLDER: set after infra/scripts/create-api-app-registration.sh
param zoneRedundant = false
param monthlyBudget = 300
param iotHubSku = 'B1'
param iotHubUnits = 1
param iotHubRetentionDays = 1
param iotHubMonthlyCost = 60
param sqlTier = 'serverless' // dev: auto-pause permitted
param sqlVCores = 2
param sqlAutoPauseDelayMinutes = 60
// Default demo/pilot model is Terra (capacity in thousand TPM). gpt-4.1-nano 2025-04-14, capacity 1, is the earlier baseline.
param modelDeployments = [
  {
    name: 'standard'
    model: 'gpt-6.1-terra'
    version: '2026-10-26'
    skuName: 'GlobalStandard'
    capacity: 100
  }
]
param apiMinReplicas = 0
param enableLocks = false
// Development relaxations (production is the template default).
param deploymentProfile = 'development'
param demoSqlAuditMinimum = true
param allowPublicNetworkAccess = false // SQL is private even if other services opt in
param allowPublicMonitoringQueries = true // Owner-approved synthetic development queries only; ingestion stays private.
param allowPublicFoundryAccess = true // Owner-approved demo access; Entra authentication stays required.
param enableAgentTelemetry = true
param keyVaultPurgeProtection = false
param registryQuarantineEnabled = false
