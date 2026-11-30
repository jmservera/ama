param prefix string
param location string
param tags object
param workspaceId string
param infrastructureSubnetId string
param vnetId string
param identityIds object
param identityClientIds object
param registryServer string
param appInsightsConnectionString string
param enableAgentTelemetry bool = false
@allowed(['local', 'test', 'development', 'staging', 'production'])
param telemetryEnvironment string = 'production'
param sqlServerFqdn string
param sqlDatabaseName string
param storageAccountName string
param foundryEndpoint string
param openAiEndpoint string
param foundryProjectName string
param foundryProjectResourceId string
param modelDeploymentNames object
param modelVersions object
param keyVaultUri string
param entraClientId string
param entraClientSecretName string = 'entra-client-secret'
@allowed(['keyvault', 'app'])
param entraCredentialStore string = 'keyvault'
param deployWorkloads bool = true
param deployBackgroundWorkloads bool = true
param entraBearerOnly bool = false
param entraRoleMap object = {}
param tokenStoreReady bool = false
param tokenStoreAccountName string = ''
param tokenMaintenanceIdentityId string = ''
param tokenMaintenanceClientId string = ''
param zoneRedundant bool = false
@allowed(['blob', 'sharepoint'])
param evidenceStore string = 'blob'
param sharePointSiteId string = ''
@description('Immutable Blob container name for hash-chained ledger head and sealed-year digests (Refs #115).')
param ledgerDigestContainer string = 'ledger-digests'
@description('Require locked WORM retention headers during scheduled ledger digest publish and verification (Refs #115).')
param ledgerDigestRequireRetentionLock bool = true
@description('Minimum required immutable retention days enforced by scheduled ledger digest publish and verification (Refs #115).')
@minValue(1)
param ledgerDigestMinRetentionDays int = 365
@description('Ranking archive container name for the Blob JSON archive (Refs #1258). Empty keeps the API on its existing configuration, where the store selects the local folder archive (a dev/test adapter, not evidence of durable storage).')
param rankingArchiveContainer string = ''
@minLength(1)
param apiImage string
@description('Minimum API replicas. Default 0 permits scale-to-zero for cost-safe demos and cold starts; set 2 explicitly for always-on production replicas.')
@minValue(0)
@maxValue(4)
param apiMinReplicas int = 0
param enableApiAi bool = false
@minLength(1)
param agentImage string
@minLength(1)
param orchestratorImage string
@minLength(1)
param importImage string

var queueEndpoint = 'https://${storageAccountName}.queue.${environment().suffixes.storage}'
var blobEndpoint = 'https://${storageAccountName}.blob.${environment().suffixes.storage}'
@description('Development only. Allows connectivity from external networks in addition to the private endpoints.')
param allowPublicNetworkAccess bool = false
@description('Use a separate external demo environment; backing-service network access is controlled independently in main.')
param demoDirectIngress bool = false
@description('Demo-only default-off public simulation lane startup binding (volatile, replica-local, one replica). Guarded in main.')
param enablePublicSimulationLane bool = false
@description('True when Front Door fronts the app; EasyAuth then builds callback URLs from the forwarded edge host.')
param behindPublicEdge bool = false
@description('Map tile URL template (https). Empty means no map background in production.')
param tileUrl string = ''
@description('Attribution text shown with the map tiles.')
param tileAttribution string = ''
@description('Owner-recorded chat privacy references (docs/reference/research/chat-demo-storage-approval-2026-11-01.md). All four refs must be set to send the settings; empty keeps chat storage refused.')
param chatDpiaRef string = ''
param chatLawfulBasisRef string = ''
param chatNoticeRef string = ''
param chatRetentionRef string = ''
@minValue(0)
param chatRetentionDays int = 0
@description('Demo-only chat model activation (owner decision 2026-11-03, Refs #891). Only the exact value approved-2026-11-03 on the direct-ingress demo API sets ZF_CHAT_DEMO_ACTIVATION and ZF_DEPLOYMENT_PROFILE=demo; anything else, and every other app, sends neither.')
param chatDemoActivation string = ''

var externalEnvironment = demoDirectIngress || allowPublicNetworkAccess

resource environmentResource 'Microsoft.App/managedEnvironments@2025-07-01' = {
  name: 'cae-${prefix}'
  location: location
  tags: tags
  properties: {
    zoneRedundant: zoneRedundant
    publicNetworkAccess: externalEnvironment ? 'Enabled' : 'Disabled'
    vnetConfiguration: {
      internal: !externalEnvironment
      infrastructureSubnetId: infrastructureSubnetId
    }
    workloadProfiles: [
      { name: 'Consumption', workloadProfileType: 'Consumption' }
    ]
    appLogsConfiguration: { destination: 'azure-monitor' }
    peerAuthentication: { mtls: { enabled: true } }
  }
}

resource diagnostics 'Microsoft.Insights/diagnosticSettings@2021-05-01-preview' = {
  scope: environmentResource
  name: 'to-log-analytics'
  properties: {
    workspaceId: workspaceId
    logs: [{ categoryGroup: 'allLogs', enabled: true }]
    metrics: [{ category: 'AllMetrics', enabled: true }]
  }
}

module dns 'envDns.bicep' = if (!externalEnvironment) {
  name: 'dns-${prefix}'
  params: {
    prefix: prefix
    tags: tags
    domain: environmentResource.properties.defaultDomain
    staticIp: environmentResource.properties.staticIp
    vnetId: vnetId
  }
}

var authEnabled = !empty(entraClientId)
var publicSimulationStore = '/state/public-simulation/store.sqlite'
var publicSimulationKey = '/state/public-simulation/hmac.key'
// Fixed trusted startup recipe: initialise only an empty pair, validate, then run the ordinary API module. Faults, including a missing module in an older image, leave the files untouched and the API starts with the lane unavailable.
var publicSimulationRecipe = '''
import os, sys
from zava_forward.core.container_hardening import ContainerHardeningError, enforce_from_env
try:
    enforce_from_env()
except ContainerHardeningError as error:
    print("Refusing to start: " + str(error), file=sys.stderr, flush=True)
    raise SystemExit(2) from None
store = "/state/public-simulation/store.sqlite"
key = "/state/public-simulation/hmac.key"
try:
    from zava_forward.core import simulation_lane as lane
    if not os.path.lexists(store) and not os.path.lexists(key):
        os.makedirs(os.path.dirname(store), mode=0o700, exist_ok=True)
        lane.provision(store, key)
    lane.Lane.open({"ZF_SIM_STORE": store, "ZF_SIM_KEY_FILE": key}).close()
except Exception as error:
    print("public simulation lane unavailable: " + str(getattr(error, "code", type(error).__name__)), file=sys.stderr)
os.execv(sys.executable, [sys.executable, "-m", "zava_forward.api"])
'''
var chatDemoActive = demoDirectIngress && chatDemoActivation == 'approved-2026-11-03'
var chatEnabled = !empty(trim(chatDpiaRef)) && !empty(trim(chatLawfulBasisRef)) && !empty(trim(chatNoticeRef)) && !empty(trim(chatRetentionRef)) && chatRetentionDays > 0

var hardeningEnv = [
  { name: 'ZF_CONTAINER_HARDENING', value: 'enforced' }
  { name: 'PYTHONDONTWRITEBYTECODE', value: '1' }
  { name: 'TMPDIR', value: '/tmp' }
  { name: 'ZF_STATE', value: '/state' }
]
var scratchVolumes = [
  { name: 'tmp', storageType: 'EmptyDir' }
  { name: 'state', storageType: 'EmptyDir' }
]
var scratchVolumeMounts = [
  { volumeName: 'tmp', mountPath: '/tmp' }
  { volumeName: 'state', mountPath: '/state' }
]

var commonEnv = concat(hardeningEnv, [
  { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: appInsightsConnectionString }
  { name: 'OTEL_SERVICE_NAMESPACE', value: 'zava-forward' }
])

var telemetryEnv = enableAgentTelemetry ? [
  { name: 'ZF_OTEL_EXPORTER', value: 'otlp' }
  { name: 'ZF_OTEL_ENDPOINT', value: 'http://127.0.0.1:4318' }
  { name: 'ZF_OTEL_ENVIRONMENT', value: telemetryEnvironment }
] : []
var collectorConfig = {
  receivers: { otlp: { protocols: { http: { endpoint: '127.0.0.1:4318' } } } }
  processors: {
    'resource/foundry': {
      attributes: [
        { key: 'microsoft.foundry.project.id', value: foundryProjectResourceId, action: 'upsert' }
      ]
    }
    'transform/foundry': {
      error_mode: 'propagate'
      trace_statements: [{
        context: 'span'
        statements: [
          'set(attributes["gen_ai.agent.id"], attributes["gen_ai.agent.name"]) where attributes["gen_ai.operation.name"] == "invoke_workflow" and IsString(attributes["gen_ai.agent.name"])'
          'set(name, Concat(["invoke_agent", attributes["gen_ai.agent.name"]], " ")) where attributes["gen_ai.operation.name"] == "invoke_workflow" and IsString(attributes["gen_ai.agent.name"])'
          'set(attributes["gen_ai.operation.name"], "invoke_agent") where attributes["gen_ai.operation.name"] == "invoke_workflow" and IsString(attributes["gen_ai.agent.name"])'
        ]
      }]
    }
  }
  exporters: {
    azuremonitor: {
      connection_string: appInsightsConnectionString
      auth: { authenticator: 'azureauth' }
    }
  }
  service: {
    extensions: ['azureauth']
    pipelines: {
      traces: { receivers: ['otlp'], processors: ['resource/foundry', 'transform/foundry'], exporters: ['azuremonitor'] }
      metrics: { receivers: ['otlp'], exporters: ['azuremonitor'] }
    }
  }
}
var apiCollector = {
  name: 'otel-collector'
  image: 'otel/opentelemetry-collector-contrib@sha256:3a457b435f530121ad979771bc23d11f7ddd2cc7be219d27db0e6c3751750118'
  args: ['--config=env:OTEL_CONFIG']
  resources: { cpu: json('0.25'), memory: '0.5Gi' }
  env: [{
    name: 'OTEL_CONFIG'
    value: string(union(collectorConfig, {
      extensions: {
        azureauth: {
          managed_identity: { client_id: identityClientIds.api }
          scopes: ['https://monitor.azure.com/.default']
        }
      }
    }))
  }]
}
var agentsCollector = union(apiCollector, {
  env: [{
    name: 'OTEL_CONFIG'
    value: string(union(collectorConfig, {
      extensions: {
        azureauth: {
          managed_identity: { client_id: identityClientIds.agents }
          scopes: ['https://monitor.azure.com/.default']
        }
      }
    }))
  }]
})

var apiContainers = [
  {
    name: 'api'
    image: apiImage
    command: enablePublicSimulationLane ? ['python', '-c', publicSimulationRecipe] : null
    resources: { cpu: json('0.5'), memory: '1Gi' }
    env: concat(commonEnv, telemetryEnv, [
      { name: 'AZURE_CLIENT_ID', value: identityClientIds.api }
      { name: 'SQL_SERVER', value: sqlServerFqdn }
      { name: 'SQL_DATABASE', value: sqlDatabaseName }
      { name: 'BLOB_ENDPOINT', value: blobEndpoint }
      { name: 'QUEUE_ENDPOINT', value: queueEndpoint }
      { name: 'KEY_VAULT_URI', value: keyVaultUri }
      { name: 'EVIDENCE_STORE', value: evidenceStore }
      { name: 'SHAREPOINT_SITE_ID', value: sharePointSiteId }
      { name: 'ENTRA_TENANT_ID', value: tenant().tenantId }
      { name: 'ENTRA_CLIENT_ID', value: entraClientId }
      // Settings read by the MVP workbench image (src/api/README.md, Configuration).
      { name: 'ZF_TILE_URL', value: tileUrl }
      { name: 'ZF_TILE_ATTRIBUTION', value: tileAttribution }
      { name: 'ZF_STORE', value: 'mssql' }
      { name: 'ZF_SQL_SERVER', value: sqlServerFqdn }
      { name: 'ZF_SQL_DATABASE', value: sqlDatabaseName }
      { name: 'ZF_SQL_AUTH', value: 'msi' }
      { name: 'ZF_SQL_CLIENT_ID', value: identityClientIds.api }
      { name: 'ZF_DOC_STORE', value: 'azure-blob' }
      { name: 'ZF_BLOB_ACCOUNT_URL', value: blobEndpoint }
      { name: 'ZF_BLOB_CONTAINER', value: 'evidence' }
      { name: 'ZF_BLOB_CLIENT_ID', value: identityClientIds.api }
    ], empty(rankingArchiveContainer) ? [] : [
      { name: 'ZF_RANKING_ARCHIVE', value: 'azure-blob' }
      { name: 'ZF_RANKING_BLOB_CONTAINER', value: rankingArchiveContainer }
    ], tokenStoreReady ? [
      // A versionless secret reference triggers the supported revision refresh on SAS rotation.
      { name: 'AUTH_TOKEN_STORE_ROTATION', secretRef: 'entra-token-store-sas' }
    ] : [], enableApiAi ? [
      { name: 'AI_ENDPOINT', value: openAiEndpoint }
      { name: 'AI_DEPLOYMENT', value: modelDeploymentNames.standard }
      { name: 'AI_DEPLOYMENT_STRONG', value: modelDeploymentNames.capable }
      { name: 'AI_MODEL_VERSION', value: modelVersions.standard }
      { name: 'AI_MODEL_VERSION_STRONG', value: modelVersions.capable }
    ] : [], authEnabled ? [
      { name: 'ZF_AUTH', value: 'trusted-proxy' }
      { name: 'ZF_TRUSTED_PROXY', value: '1' }
      { name: 'ZF_ENTRA_TENANT_ID', value: tenant().tenantId }
      { name: 'ZF_ENV', value: 'production' }
    ] : [], !chatEnabled ? [] : [
      { name: 'CHAT_DPIA_REF', value: chatDpiaRef }
      { name: 'CHAT_LAWFUL_BASIS_REF', value: chatLawfulBasisRef }
      { name: 'CHAT_NOTICE_REF', value: chatNoticeRef }
      { name: 'CHAT_RETENTION_REF', value: chatRetentionRef }
      { name: 'CHAT_RETENTION_DAYS', value: string(chatRetentionDays) }
    ], !chatDemoActive ? [] : [
      { name: 'ZF_CHAT_DEMO_ACTIVATION', value: chatDemoActivation }
      { name: 'ZF_DEPLOYMENT_PROFILE', value: 'demo' }
    ], empty(entraRoleMap) ? [] : [
      { name: 'ZF_ROLE_MAP', value: string(entraRoleMap) }
    ], !enablePublicSimulationLane ? [] : [
      { name: 'ZF_SIM_STORE', value: publicSimulationStore }
      { name: 'ZF_SIM_KEY_FILE', value: publicSimulationKey }
    ])
    // Startup holds traffic until the app listens, so the Easy Auth sidecar never forwards to a closed port (#691).
    probes: [
      { type: 'Startup', httpGet: { path: '/healthz', port: 8088 }, initialDelaySeconds: 1, periodSeconds: 3, timeoutSeconds: 3, failureThreshold: 80 }
      { type: 'Readiness', httpGet: { path: '/healthz', port: 8088 }, periodSeconds: 5, timeoutSeconds: 3, successThreshold: 1, failureThreshold: 3 }
      { type: 'Liveness', httpGet: { path: '/livez', port: 8088 }, periodSeconds: 10, timeoutSeconds: 5, failureThreshold: 6 }
    ]
    volumeMounts: scratchVolumeMounts
  }
]

resource api 'Microsoft.App/containerApps@2025-07-01' = if (deployWorkloads) {
  name: 'ca-${prefix}-api'
  location: location
  tags: union(tags, { workload: 'api', 'zava-forward-role': 'api', 'zava-forward-credential-store': entraCredentialStore, 'zava-forward-credential-name': entraClientSecretName }, demoDirectIngress ? { 'zava-forward-ingress': 'direct' } : {})
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identityIds.api}': {} }
  }
  properties: {
    managedEnvironmentId: environmentResource.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: true
        targetPort: 8088
        // Pinned: 'auto' produced about 1 to 3 percent empty-body 500s under concurrent requests (issue 810).
        transport: 'http'
        allowInsecure: false
      }
      registries: [{ server: registryServer, identity: identityIds.api }]
      secrets: concat(authEnabled && !entraBearerOnly ? [
        { name: entraClientSecretName, keyVaultUrl: '${keyVaultUri}/secrets/${entraClientSecretName}', identity: identityIds.api }
      ] : [], tokenStoreReady ? [
        { name: 'entra-token-store-sas', keyVaultUrl: '${keyVaultUri}/secrets/entra-token-store-sas', identity: identityIds.api }
      ] : [])
    }
    template: {
      containers: concat(apiContainers, enableAgentTelemetry ? [apiCollector] : [])
      volumes: scratchVolumes
      scale: {
        minReplicas: apiMinReplicas
        maxReplicas: enablePublicSimulationLane ? 1 : 4
        rules: [
          { name: 'http', http: { metadata: { concurrentRequests: '50' } } }
        ]
      }
    }
  }
  dependsOn: [dns]
}

resource apiAuth 'Microsoft.App/containerApps/authConfigs@2025-07-01' = if (deployWorkloads && authEnabled) {
  parent: api
  name: 'current'
  properties: {
    platform: { enabled: true }
    httpSettings: {
      forwardProxy: behindPublicEdge ? {
        convention: 'Custom'
        customHostHeaderName: 'X-Forwarded-Host'
        customProtoHeaderName: 'X-Forwarded-Proto'
      } : { convention: 'NoProxy' }
    }
    login: {
      tokenStore: {
        enabled: tokenStoreReady
        azureBlobStorage: tokenStoreReady ? { sasUrlSettingName: 'entra-token-store-sas' } : null
      }
    }
    globalValidation: {
      unauthenticatedClientAction: entraBearerOnly ? 'Return401' : 'RedirectToLoginPage'
      redirectToProvider: 'azureactivedirectory'
      excludedPaths: ['/healthz', '/readyz', '/', '/welcome.html', '/style.css', '/zava-logo.png', '/sign-in']
    }
    identityProviders: {
      azureActiveDirectory: {
        enabled: true
        login: {
          loginParameters: tokenStoreReady
            ? ['scope=openid profile email https://graph.microsoft.com/User.Read offline_access', 'prompt=select_account']
            : ['prompt=select_account']
        }
        registration: {
          openIdIssuer: '${environment().authentication.loginEndpoint}${tenant().tenantId}/v2.0'
          clientId: entraClientId
          clientSecretSettingName: entraBearerOnly ? null : entraClientSecretName
        }

        validation: {
          allowedAudiences: entraBearerOnly ? [entraClientId, 'api://${entraClientId}'] : ['api://${entraClientId}']
        }
      }
    }
  }
}

resource tokenRenewal 'Microsoft.App/jobs@2025-07-01' = if (deployWorkloads && deployBackgroundWorkloads && !empty(tokenMaintenanceIdentityId)) {
  name: demoDirectIngress ? 'job-${prefix}-auth' : 'job-${prefix}-auth-renewal'
  location: location
  tags: union(tags, { workload: 'entra-token-maintenance', dataClassification: 'authentication-secrets' })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${tokenMaintenanceIdentityId}': {} }
  }
  properties: {
    environmentId: environmentResource.id
    workloadProfileName: 'Consumption'
    configuration: {
      triggerType: 'Schedule'
      replicaTimeout: 180
      replicaRetryLimit: 2
      scheduleTriggerConfig: { cronExpression: '0 3 * * *', parallelism: 1, replicaCompletionCount: 1 }
      registries: [{ server: registryServer, identity: tokenMaintenanceIdentityId }]
    }
    template: {
      containers: [{
        name: 'auth-renewal'
        image: orchestratorImage
        command: ['python', '-m', 'zava_forward.orchestrator.token_store']
        resources: { cpu: json('0.25'), memory: '0.5Gi' }
        env: concat(hardeningEnv, [
          { name: 'AZURE_CLIENT_ID', value: tokenMaintenanceClientId }
          { name: 'TOKEN_STORAGE_ACCOUNT', value: tokenStoreAccountName }
          { name: 'KEY_VAULT_URI', value: keyVaultUri }
        ])
        volumeMounts: scratchVolumeMounts
      }]
      volumes: scratchVolumes
    }
  }
}

var agentsContainers = [
  {
    name: 'agents'
    image: agentImage
    command: ['python', '-m', 'zava_forward.agents']
    args: ['serve']
    resources: { cpu: json('0.5'), memory: '1Gi' }
    env: concat(commonEnv, telemetryEnv, [
      { name: 'AZURE_CLIENT_ID', value: identityClientIds.agents }
      { name: 'FOUNDRY_ENDPOINT', value: foundryEndpoint }
      { name: 'FOUNDRY_PROJECT', value: foundryProjectName }
      { name: 'MODEL_DEPLOYMENT_DEFAULT', value: modelDeploymentNames.standard }
      { name: 'MODEL_DEPLOYMENT_CAPABLE', value: modelDeploymentNames.capable }
      { name: 'QUEUE_ENDPOINT', value: queueEndpoint }
      { name: 'TASK_QUEUE', value: 'agent-tasks' }
      { name: 'POISON_QUEUE', value: 'agent-tasks-poison' }
      { name: 'API_BASE_URL', value: 'https://${api!.properties.configuration.ingress.fqdn}' }
      { name: 'API_AUDIENCE', value: 'api://${entraClientId}' }
    ])
    volumeMounts: scratchVolumeMounts
  }
]

// The agent runner has no database, blob or write credential. It reads context and posts proposals only through the API tool contract.
resource agents 'Microsoft.App/containerApps@2025-07-01' = if (deployWorkloads && deployBackgroundWorkloads) {
  name: 'ca-${prefix}-agents'
  location: location
  tags: union(tags, { workload: 'agents' })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identityIds.agents}': {} }
  }
  properties: {
    managedEnvironmentId: environmentResource.id
    workloadProfileName: 'Consumption'
    configuration: {
      activeRevisionsMode: 'Single'
      registries: [{ server: registryServer, identity: identityIds.agents }]
    }
    template: {
      containers: concat(agentsContainers, enableAgentTelemetry ? [agentsCollector] : [])
      volumes: scratchVolumes
      scale: {
        minReplicas: 0
        maxReplicas: 5
        rules: [
          {
            name: 'agent-task-queue'
            custom: {
              type: 'azure-queue'
              metadata: {
                accountName: storageAccountName
                queueName: 'agent-tasks'
                queueLength: '5'
                cloud: 'AzurePublicCloud'
              }
              identity: identityIds.agents
            }
          }
        ]
      }
    }
  }
}

resource orchestrator 'Microsoft.App/jobs@2025-07-01' = if (deployWorkloads && deployBackgroundWorkloads) {
  name: demoDirectIngress ? 'job-${prefix}-orch' : 'job-${prefix}-orchestrator'
  location: location
  tags: union(tags, { workload: 'orchestrator' })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identityIds.orchestrator}': {} }
  }
  properties: {
    environmentId: environmentResource.id
    workloadProfileName: 'Consumption'
    configuration: {
      triggerType: 'Schedule'
      replicaTimeout: 300
      replicaRetryLimit: 1
      scheduleTriggerConfig: {
        cronExpression: '*/5 * * * *'
        parallelism: 1
        replicaCompletionCount: 1
      }
      registries: [{ server: registryServer, identity: identityIds.orchestrator }]
    }
    template: {
      containers: [
        {
          name: 'orchestrator'
          image: orchestratorImage
          command: ['python', '-m', 'zava_forward.orchestrator']
          args: ['run']
          resources: { cpu: json('0.25'), memory: '0.5Gi' }
          env: concat(commonEnv, [
            { name: 'AZURE_CLIENT_ID', value: identityClientIds.orchestrator }
            { name: 'QUEUE_ENDPOINT', value: queueEndpoint }
            { name: 'TASK_QUEUE', value: 'agent-tasks' }
            { name: 'API_BASE_URL', value: 'https://${api!.properties.configuration.ingress.fqdn}' }
            { name: 'API_AUDIENCE', value: 'api://${entraClientId}' }
          ])
          volumeMounts: scratchVolumeMounts
        }
      ]
      volumes: scratchVolumes
    }
  }
}

resource ledgerVerify 'Microsoft.App/jobs@2025-07-01' = if (deployWorkloads && deployBackgroundWorkloads) {
  name: demoDirectIngress ? 'job-${prefix}-audit' : 'job-${prefix}-ledger-verify'
  location: location
  tags: union(tags, { workload: 'ledger-verify' })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identityIds.internal}': {} }
  }
  properties: {
    environmentId: environmentResource.id
    workloadProfileName: 'Consumption'
    configuration: {
      triggerType: 'Schedule'
      replicaTimeout: 900
      replicaRetryLimit: 0
      scheduleTriggerConfig: {
        cronExpression: '0 2 * * *'
        parallelism: 1
        replicaCompletionCount: 1
      }
      registries: [{ server: registryServer, identity: identityIds.internal }]
    }
    template: {
      containers: [
        {
          name: 'ledger-verify'
          image: orchestratorImage
          command: ['python', '-m', 'zava_forward.orchestrator.digest_blob', '--publish']
          resources: { cpu: json('0.5'), memory: '1Gi' }
          env: concat(commonEnv, [
            { name: 'AZURE_CLIENT_ID', value: identityClientIds.internal }
            { name: 'ZF_STORE', value: 'mssql' }
            { name: 'ZF_SQL_SERVER', value: sqlServerFqdn }
            { name: 'ZF_SQL_DATABASE', value: sqlDatabaseName }
            { name: 'ZF_SQL_AUTH', value: 'msi' }
            { name: 'ZF_SQL_CLIENT_ID', value: identityClientIds.internal }
            { name: 'ZF_DIGEST_ACCOUNT_URL', value: blobEndpoint }
            { name: 'ZF_DIGEST_CONTAINER', value: ledgerDigestContainer }
            { name: 'ZF_DIGEST_CLIENT_ID', value: identityClientIds.internal }
            { name: 'ZF_DIGEST_DIR', value: '/tmp/digests' }
            { name: 'ZF_DIGEST_REQUIRE_RETENTION_LOCK', value: ledgerDigestRequireRetentionLock ? 'true' : 'false' }
            { name: 'ZF_DIGEST_MIN_RETENTION_DAYS', value: string(ledgerDigestMinRetentionDays) }
          ])
          volumeMounts: scratchVolumeMounts
        }
      ]
      volumes: scratchVolumes
    }
  }
}

resource rankingPublish 'Microsoft.App/jobs@2025-07-01' = if (deployWorkloads && deployBackgroundWorkloads && !empty(rankingArchiveContainer)) {
  name: demoDirectIngress ? 'job-${prefix}-rank' : 'job-${prefix}-rank-publish'
  location: location
  tags: union(tags, { workload: 'ranking-publish' })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identityIds.internal}': {} }
  }
  properties: {
    environmentId: environmentResource.id
    workloadProfileName: 'Consumption'
    configuration: {
      triggerType: 'Schedule'
      replicaTimeout: 900
      replicaRetryLimit: 0
      scheduleTriggerConfig: {
        cronExpression: '30 2 * * *'
        parallelism: 1
        replicaCompletionCount: 1
      }
      registries: [{ server: registryServer, identity: identityIds.internal }]
    }
    template: {
      containers: [
        {
          name: 'ranking-publish'
          image: orchestratorImage
          command: ['python', '-m', 'zava_forward.orchestrator.ranking_publish']
          resources: { cpu: json('0.5'), memory: '1Gi' }
          env: concat(commonEnv, [
            { name: 'AZURE_CLIENT_ID', value: identityClientIds.internal }
            { name: 'ZF_STORE', value: 'mssql' }
            { name: 'ZF_SQL_SERVER', value: sqlServerFqdn }
            { name: 'ZF_SQL_DATABASE', value: sqlDatabaseName }
            { name: 'ZF_SQL_AUTH', value: 'msi' }
            { name: 'ZF_SQL_CLIENT_ID', value: identityClientIds.internal }
            { name: 'ZF_BLOB_ACCOUNT_URL', value: blobEndpoint }
            { name: 'ZF_BLOB_CLIENT_ID', value: identityClientIds.internal }
            { name: 'ZF_RANKING_ARCHIVE', value: 'azure-blob' }
            { name: 'ZF_RANKING_BLOB_CONTAINER', value: rankingArchiveContainer }
          ])
          volumeMounts: scratchVolumeMounts
        }
      ]
      volumes: scratchVolumes
    }
  }
}

resource importJob 'Microsoft.App/jobs@2025-07-01' = if (deployWorkloads && deployBackgroundWorkloads) {
  name: demoDirectIngress ? 'job-${prefix}-load' : 'job-${prefix}-import'
  location: location
  tags: union(tags, { workload: 'import' })
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identityIds.import}': {} }
  }
  properties: {
    environmentId: environmentResource.id
    workloadProfileName: 'Consumption'
    configuration: {
      triggerType: 'Event'
      replicaTimeout: 900
      replicaRetryLimit: 1
      eventTriggerConfig: {
        parallelism: 1
        replicaCompletionCount: 1
        scale: {
          minExecutions: 0
          maxExecutions: 2
          pollingInterval: 30
          rules: [
            {
              name: 'import-queue'
              type: 'azure-queue'
              metadata: {
                accountName: storageAccountName
                queueName: 'import-jobs'
                queueLength: '1'
                cloud: 'AzurePublicCloud'
              }
              identity: identityIds.import
            }
          ]
        }
      }
      registries: [{ server: registryServer, identity: identityIds.import }]
    }
    template: {
      containers: [
        {
          name: 'import'
          image: importImage
          command: ['python', '-m', 'zava_forward.importer']
          args: ['run']
          resources: { cpu: json('0.5'), memory: '1Gi' }
          env: concat(commonEnv, [
            { name: 'AZURE_CLIENT_ID', value: identityClientIds.import }
            { name: 'ZF_STORE', value: 'mssql' }
            { name: 'SQL_SERVER', value: sqlServerFqdn }
            { name: 'SQL_DATABASE', value: sqlDatabaseName }
            { name: 'BLOB_ENDPOINT', value: blobEndpoint }
            { name: 'QUEUE_ENDPOINT', value: queueEndpoint }
            { name: 'IMPORT_QUEUE', value: 'import-jobs' }
          ])
          volumeMounts: scratchVolumeMounts
        }
      ]
      volumes: scratchVolumes
    }
  }
}

output environmentId string = environmentResource.id
output environmentName string = environmentResource.name
output apiFqdn string = deployWorkloads ? api!.properties.configuration.ingress.fqdn : ''
output apiName string = deployWorkloads ? api!.name : ''
output apiId string = deployWorkloads ? api!.id : ''
@description('Apps with public ingress. Only the API (web app and employee API) is public; agents, orchestrator, jobs and the import job declare no ingress.')
output publicIngressApps array = deployWorkloads ? [api!.name] : []
output ledgerVerifyJobName string = deployWorkloads && deployBackgroundWorkloads ? ledgerVerify!.name : ''
