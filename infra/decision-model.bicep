// Microsoft-Decision-1.1 deployment for the gap_check AI task (issue #2618, synthetic demo).
// Adds one model deployment to the existing Foundry account. It does not change the account,
// its network settings, its authentication or the standard/capable deployments, and it grants no role:
// callers keep the identity and role they already use for the account.
targetScope = 'resourceGroup'

@description('Name of the existing Foundry (AIServices) account in this resource group.')
param accountName string

@description('Deployment name that callers put in the "model" field of a systemone request.')
param deploymentName string = 'decision'

@description('Documented serving types for Decision 1.1 are GlobalStandard and DataZoneStandard.')
@allowed(['GlobalStandard', 'DataZoneStandard'])
param skuName string = 'GlobalStandard'

@description('Capacity units. Keep small: the demo makes a few bounded calls.')
@minValue(1)
param capacity int = 1

resource account 'Microsoft.CognitiveServices/accounts@2025-06-01' existing = {
  name: accountName
}

resource decision 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: account
  name: deploymentName
  sku: {
    name: skuName
    capacity: capacity
  }
  properties: {
    model: {
      format: 'Microsoft'
      name: 'Microsoft-Decision-1.1'
      version: '1'
    }
    versionUpgradeOption: 'NoAutoUpgrade'
  }
}

output deploymentName string = decision.name
output modelVersion string = '${decision.properties.model.name}-${decision.properties.model.version}'
