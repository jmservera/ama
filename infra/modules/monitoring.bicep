param prefix string
param location string
param tags object
@description('Workspace default retention, including AI evidence in shared tables. Production keeps 90 days; development passes 31, the included tier (owner, 2026-12-05, Refs #2870).')
param retentionInDays int = 90
@description('Retention for ordinary diagnostic tables that hold no AI records (ContainerAppHTTPLogs, ContainerAppSystemLogs). Production keeps 90; development passes 31 (Refs #2870).')
@minValue(30)
@maxValue(730)
param ordinaryTableRetentionDays int = 90
@description('Billable ingestion in GB over 24 hours that raises a warning. A warning only: no workspace daily cap is set because a cap would stop AI audit ingestion.')
@minValue(1)
param ingestionWarningGbPerDay int = 5
param alertEmail string
@description('Optional Teams Workflows webhook URL for operations alerts.')
@secure()
param teamsWebhookUrl string = ''
param peSubnetId string
param zoneIds object
@description('Development only. Allows connectivity from external networks in addition to the private endpoints.')
param allowPublicNetworkAccess bool = false
@description('Explicit development-only exception for authenticated portal/Foundry queries. Does not enable public ingestion.')
param allowPublicQueries bool = false

resource workspace 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'log-${prefix}'
  location: location
  tags: tags
  properties: {
    sku: { name: 'PerGB2018' }
    retentionInDays: retentionInDays
    features: {
      disableLocalAuth: true
      enableLogAccessUsingOnlyResourcePermissions: true
    }
    publicNetworkAccessForIngestion: allowPublicNetworkAccess ? 'Enabled' : 'Disabled'
    publicNetworkAccessForQuery: allowPublicNetworkAccess || allowPublicQueries ? 'Enabled' : 'Disabled'
  }
}

resource ordinaryTables 'Microsoft.OperationalInsights/workspaces/tables@2022-10-01' = [for table in ['ContainerAppHTTPLogs', 'ContainerAppSystemLogs']: {
  parent: workspace
  name: table
  properties: {
    plan: 'Analytics'
    retentionInDays: ordinaryTableRetentionDays
    totalRetentionInDays: ordinaryTableRetentionDays
  }
}]

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: 'appi-${prefix}'
  location: location
  tags: tags
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: workspace.id
    DisableLocalAuth: true
    publicNetworkAccessForIngestion: allowPublicNetworkAccess ? 'Enabled' : 'Disabled'
    publicNetworkAccessForQuery: allowPublicNetworkAccess || allowPublicQueries ? 'Enabled' : 'Disabled'
  }
}

resource scope 'microsoft.insights/privateLinkScopes@2021-07-01-preview' = {
  name: 'ampls-${prefix}'
  location: 'global'
  tags: tags
  properties: {
    accessModeSettings: {
      ingestionAccessMode: 'PrivateOnly'
      queryAccessMode: 'PrivateOnly'
    }
  }
}

resource scopedWorkspace 'microsoft.insights/privateLinkScopes/scopedResources@2021-07-01-preview' = {
  parent: scope
  name: 'scoped-law'
  properties: { linkedResourceId: workspace.id }
}

resource scopedInsights 'microsoft.insights/privateLinkScopes/scopedResources@2021-07-01-preview' = {
  parent: scope
  name: 'scoped-appi'
  properties: { linkedResourceId: appInsights.id }
  dependsOn: [scopedWorkspace]
}

module endpoint 'privateEndpoint.bicep' = {
  name: 'pe-ampls'
  params: {
    name: 'ampls-${prefix}'
    location: location
    tags: tags
    subnetId: peSubnetId
    targetResourceId: scope.id
    groupId: 'azuremonitor'
    dnsZoneIds: [zoneIds.monitor, zoneIds.oms, zoneIds.ods, zoneIds.agentsvc, zoneIds.blob]
  }
  dependsOn: [scopedInsights]
}

resource actionGroup 'Microsoft.Insights/actionGroups@2023-01-01' = {
  name: 'ag-${prefix}-ops'
  location: 'global'
  tags: tags
  properties: {
    groupShortName: 'ama-ops'
    enabled: true
    emailReceivers: [
      {
        name: 'operations'
        emailAddress: alertEmail
        useCommonAlertSchema: true
      }
    ]
    webhookReceivers: empty(teamsWebhookUrl) ? [] : [
      {
        name: 'teams-operations'
        serviceUri: teamsWebhookUrl
        useCommonAlertSchema: true
      }
    ]
  }
}

resource ingestionWarning 'Microsoft.Insights/scheduledQueryRules@2023-03-15-preview' = {
  name: 'alert-${prefix}-la-ingestion'
  location: location
  tags: tags
  properties: {
    displayName: 'Log Analytics daily ingestion above warning level'
    description: 'Warning only, not a cap. Billable ingestion over 24 hours exceeded ${ingestionWarningGbPerDay} GB; inspect the Usage table by DataType. No workspace daily cap is configured because a cap would stop AI audit ingestion. Proposed owner: Digital service owner. Runbook: https://github.com/jmservera/ama/blob/main/infra/monitoring-runbooks.md#la-ingestion'
    severity: 3
    enabled: true
    scopes: [workspace.id]
    evaluationFrequency: 'PT1H'
    windowSize: 'P1D'
    criteria: {
      allOf: [
        {
          query: 'Usage | where IsBillable == true | summarize IngestedGb = sum(Quantity) / 1024'
          timeAggregation: 'Maximum'
          metricMeasureColumn: 'IngestedGb'
          operator: 'GreaterThan'
          threshold: ingestionWarningGbPerDay
          failingPeriods: { numberOfEvaluationPeriods: 1, minFailingPeriodsToAlert: 1 }
        }
      ]
    }
    actions: { actionGroups: [actionGroup.id] }
  }
}

output workspaceId string = workspace.id
output workspaceName string = workspace.name
output appInsightsId string = appInsights.id
output appInsightsName string = appInsights.name
output appInsightsConnectionString string = appInsights.properties.ConnectionString
output actionGroupId string = actionGroup.id
