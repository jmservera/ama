param name string
param databaseName string
param location string
@description('Region of the private endpoint, which must match the VNet. Defaults to location.')
param endpointLocation string = location
param tags object
param workspaceId string
param peSubnetId string
param zoneId string
param entraAdminGroupName string
param entraAdminGroupObjectId string
@allowed(['Group', 'User', 'Application'])
param entraAdminPrincipalType string = 'Group'
param enableLock bool
@description('Production default true records BATCH_COMPLETED_GROUP in the server audit. Only the development profile may set false (main.bicep guard), leaving authentication events as the sole audited groups to cut Log Analytics ingestion (Refs #2870).')
param auditBatchCompleted bool = true
param zoneRedundant bool = false
@description('serverless (GP_S_Gen5, dev), provisioned (GP_Gen5, pilot; ADR 0002 decision 1) or dtu (Standard S0, 10 DTU, demo only; ignores vCores and auto-pause).')
@allowed(['serverless', 'provisioned', 'dtu'])
param sqlTier string = 'serverless'
@description('vCores: the serverless maximum, or the provisioned count.')
@minValue(1)
@maxValue(80)
param maxVCores int = 2
@description('Serverless only. Minutes idle before auto-pause; -1 disables. Ignored for provisioned.')
@minValue(-1)
param autoPauseDelayMinutes int = 60
@description('Backup storage redundancy. Empty derives Zone when zoneRedundant, otherwise Local.')
@allowed(['', 'Local', 'Zone', 'Geo', 'GeoZone'])
param backupStorageRedundancy string = ''
@description('Point-in-time restore window in days. The legal retention period is a separate decision (#121).')
@minValue(1)
@maxValue(35)
param backupRetentionDays int = 14

var serverless = sqlTier == 'serverless'
var dtuSku = { name: 'Standard', tier: 'Standard', capacity: 10 }
var vCoreSku = {
  name: serverless ? 'GP_S_Gen5' : 'GP_Gen5'
  tier: 'GeneralPurpose'
  family: 'Gen5'
  capacity: maxVCores
}

resource server 'Microsoft.Sql/servers@2024-05-01-preview' = {
  name: name
  location: location
  tags: tags
  properties: {
    minimalTlsVersion: '1.2'
    publicNetworkAccess: 'Disabled'
    restrictOutboundNetworkAccess: 'Disabled'
    administrators: {
      administratorType: 'ActiveDirectory'
      principalType: entraAdminPrincipalType
      login: entraAdminGroupName
      sid: entraAdminGroupObjectId
      tenantId: tenant().tenantId
      azureADOnlyAuthentication: true
    }
  }
}

resource database 'Microsoft.Sql/servers/databases@2024-05-01-preview' = {
  parent: server
  name: databaseName
  location: location
  tags: tags
  sku: sqlTier == 'dtu' ? dtuSku : vCoreSku
  properties: {
    collation: 'SQL_Latin1_General_CP1_CI_AS'
    zoneRedundant: zoneRedundant
    requestedBackupStorageRedundancy: !empty(backupStorageRedundancy) ? backupStorageRedundancy : (zoneRedundant ? 'Zone' : 'Local')
    // Ledger gives tamper-evident history for transitions, approvals and audit records (NFR-004).
    isLedgerOn: true
    // Provisioned databases reject serverless settings; null omits them.
    autoPauseDelay: serverless ? autoPauseDelayMinutes : null
    minCapacity: serverless ? json('0.5') : null
  }
}

resource backupRetention 'Microsoft.Sql/servers/databases/backupShortTermRetentionPolicies@2024-05-01-preview' = {
  parent: database
  name: 'default'
  properties: { retentionDays: backupRetentionDays }
}

resource serverAudit 'Microsoft.Sql/servers/auditingSettings@2024-05-01-preview' = {
  parent: server
  name: 'default'
  properties: {
    state: 'Enabled'
    isAzureMonitorTargetEnabled: true
    auditActionsAndGroups: concat(
      [
        'SUCCESSFUL_DATABASE_AUTHENTICATION_GROUP'
        'FAILED_DATABASE_AUTHENTICATION_GROUP'
      ],
      auditBatchCompleted ? ['BATCH_COMPLETED_GROUP'] : []
    )
  }
}

resource threatProtection 'Microsoft.Sql/servers/securityAlertPolicies@2024-05-01-preview' = {
  parent: server
  name: 'Default'
  properties: { state: 'Enabled' }
}

resource masterDb 'Microsoft.Sql/servers/databases@2024-05-01-preview' existing = {
  parent: server
  name: 'master'
}

resource serverDiagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  scope: masterDb
  name: 'sql-audit-to-log-analytics'
  properties: {
    workspaceId: workspaceId
    logs: [
      { category: 'SQLSecurityAuditEvents', enabled: true }
    ]
  }
  dependsOn: [serverAudit]
}

resource databaseDiagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  scope: database
  name: 'to-log-analytics'
  properties: {
    workspaceId: workspaceId
    logs: [
      { categoryGroup: 'allLogs', enabled: true }
    ]
    metrics: [{ category: 'Basic', enabled: true }]
  }
}

resource lock 'Microsoft.Authorization/locks@2020-05-01' = if (enableLock) {
  scope: server
  name: 'do-not-delete'
  properties: { level: 'CanNotDelete' }
}

module endpoint 'privateEndpoint.bicep' = {
  name: 'pe-${name}'
  params: {
    name: name
    location: endpointLocation
    tags: tags
    subnetId: peSubnetId
    targetResourceId: server.id
    groupId: 'sqlServer'
    dnsZoneIds: [zoneId]
  }
}

output id string = server.id
output fqdn string = server.properties.fullyQualifiedDomainName
output databaseName string = database.name
