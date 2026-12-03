import lab_credentials
import json
import urllib.request, urllib.error, urllib.parse
import logging
import time
import re
import requests
from requests_toolbelt import MultipartEncoder
from api.common.globals import GmsTestGlobals
from api.common.utils import compareVersion
from api.common.http_exceptions import EnhancedHTTPException

logger = logging.getLogger(__name__)

import ssl

ssl._create_default_https_context = ssl._create_unverified_context
GMS_CURRENT_VERSION = None

class GmsRestURL(object):
    ACTION_LIMITED = "action?limit=100&logLevel=1&username=&appliance=&_=%s"
    ACTION_LIMITED_NEW = "action?limit=100&logLevel=1&username=&appliance=&startTime=%s&endTime=%s&_=%s"
    ACTION_LIMITED_NEW1 = "action?limit=1000&logLevel=1&username=&appliance=&startTime=%s&endTime=%s&_=%s"
    ADVANCED_PROPERTIES = "gms/advancedProperties"
    ADVANCED_PROPERTIES_DEFAULT_VALUE = "gms/advancedProperties/defaultValue"
    GMSSERVER_RESTART = "gmsserver/restart"
    ADMIN_DISTANCE = "/appliance/adminDistance?nePk=%s&cached=true"
    ACTION_STATUS = "action/status%s"
    APPLIANCE = "appliance"
    APPLIANCE_BGP_NEIGHBOR = "appliance/rest?nePk=%s&url=bgp/config/neighbor"
    APPLIANCE_BGP_NEIGHBOR_NEIGHBORIP = "appliance/rest?nePk=%s&url=bgp/config/neighbor/%s"
    APPLIANCE_PT_TUNNEL = "appliance/rest?nePk=%s&url=thirdPartyTunnels/config"
    APPLIANCE_PT_TUNNEL_DELETE = "appliance/rest?nePk=%s&url=thirdPartyTunnels/deleteMultiple"
    APPLIANCE_ALARM = "alarm/appliance"
    APPLIANCE_ALARM_VIEW_ALL_10 = "alarm/appliance?view=all&&&maxAlarms=10&&"
    APPLIANCE_ALARM_VIEW_ALL_20 = "alarm/appliance?view=all&&&maxAlarms=20&&"
    APPLIANCE_ALARM_VIEW_ALL_30 = "alarm/appliance?view=all&&&maxAlarms=30&&"
    APPLIANCE_ALARM_VIEW_ALL_10000 = "alarm/appliance?view=all&&&maxAlarms=10000&&"
    APPLIANCE_ALARM_VIEW_ALL_10000_TIME_FRAME = "alarm/appliance?view=all&&&maxAlarms=10000&from=%s&to=%s"
    APPLIANCE_ALARM_ACTIVE = "alarm/appliance?view=active"
    APPLIANCE_ALARM_ACTIVE_MAX10 = "alarm/appliance?view=active&&&maxAlarms=10&&"
    APPLIANCE_ALARM_ACTIVE_MAX5 = "alarm/appliance?view=active&&&maxAlarms=5&&"
    ALARM_GMS = "alarm/gms"
    ALARM_GMS_DESCRIPTION2 = "alarm/description2"
    ALARM_GMS_ACTIVE = "alarm/gms?view=active&&&"
    ALARM_GMS_ALL = "alarm/gms?view=all&&&"
    ALAEM_SUMMARY = "alarm/summary"
    ALARM_CUS_SEVERITY = "alarm/customization/severity"
    ALARM_DELAYEMAIL = "alarm/delayEmail"
    ALARM_NOTIFICATION = "alarm/notification"
    ALARM_ACKNOWLEDGEMENT_APPLIANCE = "alarm/acknowledgement/appliance"
    ALARM_ACKNOWLEDGEMENT_GMS = "alarm/acknowledgement/gms"
    ALARM_CONFIG = "alarm/alarmConfig"
    ALARM_CLEARANCE_APPLIANCE = "alarm/clearance/appliance"
    ALARM_CLEARANCE_GMS = "alarm/clearance/gms"
    ALARM_COUNT_APPLIANCE = "alarm/count/appliance"
    ALARM_CORRELATED_ALARMS = "alarm/correlatedAlarms"
    ALARM_CORRELATED_RC_ALARMS = "alarm/correlatedRcAlarms"
    ALARM_APPLIANCE_SUB_ALARMS = "alarm/applianceSubAlarms"
    ALARM_NOTE_APPLIANCE = "alarm/note/appliance"
    ALARM_NOTE_GMS = "alarm/note/gms"
    ALARM_SUPPRESS = "alarm/suppress"
    ALARM_CORRELATION_SETTINGS = "alarm/correlationSettings"
    ALARM_CORRELATION_STATUS = "alarm/correlationStatus"
    ALARM_RESET_CORRELATION = "alarm/resetCorrelation"
    API_KEY = "apiKey"
    API_KEYS = "apiKey?name=%s"
    APPLIANCE_BACKUP_NEID = "appliance/backup?nePk=%s"
    APPLIANCE_CHANGEGROUP_ID = "appliance/changeGroup?groupPk=%s"
    APPLIANCE_DELETEFORDISCOVERY_ID = "appliance/deleteForDiscovery?nePk=%s"
    APPLIANCE_DENIED = "appliance/denied"
    APPLIANCE_DENIED_DELETE = "appliance/denied/delete"
    APPLIANCE_DISCOVERED = "appliance/discovered"
    APPLIANCE_DISCOVERED_ADD_ID = "appliance/discovered/add?id=%s"
    APPLIANCE_DISCOVERED_APPROVE_ID = "appliance/discovered/approve?id=%s"
    APPLIANCE_REDISCOVERED_ID = "appliance/rediscoverAppliance?id=%s"
    APPLIANCE_EXTRAINFO_NEPK = "appliance/extraInfo?nePk=%s"
    APPLIANCE_NEPK = "appliance?nePk=%s"
    APPLIANCE_LOOPBACK = "appliance/rest?nePk=%s&url=virtualif/loopback"
    APPLIANCE_VTI = "appliance/rest?nePk=%s&url=virtualif/vti"
    APPLIANCE_GET_VTI = "virtualif/vti?nePk=%s&cached=true"
    APPLIANCE_PPPOE = "appliance/rest?nePk=%s&url=virtualif/pppoe/config"
    APPLIANCE_PPPOE_DEL = "appliance/pppoe?nePk=%s&pppoeName=%s"
    APPLIANCE_NETWORKROLEANDSITE = "appliance/networkRoleAndSite?nePk=%s"
    APPLIANCE_NEW = "appliance/new"
    APPLIANCE_REST_NEPK_DEPLOYMENT = "appliance/rest?nePk=%s&url=deployment"
    APPLIANCE_REST_NEPK_DNSCACHE_CONFIG = "appliance/rest?nePk=%s&url=dnsCache/config"
    APPLIANCE_REST_NEPK_AUTHENTICATION = "appliance/rest?nePk=%s&url=authentication"
    APPLIANCE_REST_NEPK_SCALARS = "appliance/rest?nePk=%s&url=scalars"
    APPLIANCE_REST_NEPK_WANNEXTHOPHEALTH_CONFIG = "appliance/rest?nePk=%s&url=wanNextHopHealth/config"
    APPLIANCE_REST_NEPK_TUNGLOBALCONFIG = "appliance/rest?nePk=%s&url=tunGlobalConfig"
    APPLIANCE_RESYNC = "applianceResync"
    APPLIANCE_SW_VERSION = "appliancesSoftwareVersions?nePk=%s&cached=%s"
    APPLIANCE_URL = "appliance?nePk=%s&url=%s"
    AUTHENTICATION_LOGIN = "authentication/login"
    AUTHENTICATION_LOGOUT = "authentication/logout"
    AUTHENTICATION = "authentication"
    APPLIANCE_STATSCONFIG = "appliance/statsConfig"
    APPLIANCE_EXTRAINFOR_NEPK = "appliance/extraInfo?nePk=%s"
    BANNERS_NEPK = "banners?nePk=%s&cached=%s"
    BROADCASTCLI = "broadcastCli"
    BRANDCUSTOMIZATION = "brandCustomization"
    SECURITY_ADVANCED_SETTINGS = "security/advancedSettings"
    SYSTEMINFO = "systemInfo?nePk=%s&cached=%s"
    SYSTEMINFO_SYS = "systemInfo/system?nePk=%s&cached=%s"
    SNMP = "snmp?nePk=%s&cached=%s"
    REGIONS = "regions"
    REGIONS_NAME = "regions"
    REGIONS_APP = "regions/appliances"
    REGION_DELETE = "regions?regionId=%s"
    REGIONS_NEPK = "gms/regions/region/%s"
    REGIONS_APP_NEPK= "regions/appliances?nePk=%s"
    RBAC_ROLE = "rbac/role"
    RBAC_ASSET = "rbac/asset"
    RBAC_ASSET_DELETE = "rbac/asset/%s"
    RBAC_ASSIGNMENT = "rbac/assignment"
    BGPCONFIG = "bgp/config/system"
    BGPSTATE = "bgp/state?nePk=%s"
    DHCPCONFIG = "dhcpConfig"
    #DHCPCONFIG_LEASES_NEPK = "dhcpConfig/leases/%s"&maxLease=10000
    #DHCPCONFIG_LEASES_NEPK = "dhcpConfig/leases?nePk=%s&cached=false"
    #<redacted-ip>+
    DHCPCONFIG_LEASES_NEPK = "dhcpConfig/leases?nePk=%s&cached=false&maxLease=10000"
    DHCPCONFIG_STATE_FAILOVER_NEPK = "dhcpConfig/state/failover?nePk=%s&cached=false"
    DEPLOYMENT_NEPK = "deployment?nePk=%s"
    DEPLOYMENT_VALIDATE_NEPK = "deployment/validate?nePk=%s"
    EXCEPTION_TUNNEL = "exception/tunnel"
    EXCEPTION_TUNNEL_ID = "exception/tunnel"
    FLOW = "flow?nePk=%s"
    FLOW_GET="flow?nePk=%s&application=&applicationGroup=&protocol=&ip1=&ip2=&port1=&port2=&zoneEither=any&vlan=&dscp=any&bytes=last5m&mask1=&mask2=&ipEitherFlag=true&portEitherFlag=true&filter=all&edgeHA=false&builtIn=false&uptime=anytime&duration=any&maxFlows=10000&"
    FLOW_ALL ="flow?nePk=%s&ipEitherFlag=true&portEitherFlag=true&&&&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&&bytes=total&duration=any&"
    FLOW_DETAILS2="flow/flowDetails2?nePk=%s&id=%s&seq=%s"
    FLOW_BANDWIDTH_STATS = "flow/flowBandwidthStats?nePk=%s"
    FLOW_RESET = "flow/flowReset?nePk=%s"
    FLOW_BUILT = "flow?nePk=%s&ipEitherFlag=true&portEitherFlag=true&&&&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=true&&bytes=total&duration=any&"
    FLOWREDIRECTION_CONFIG = "flowRedirection/config"
    GMSCONFIG_HEALTH_THRESHOLD_CONFIG = "gmsConfig/healthThresholdConfig"
    GMSCONFIG_TREECONFIG = "gmsConfig/treeConfig?resourceKey=admin"
    GMSCONFIG = "gmsConfig"
    GMSSERVER_INFO = "gmsserver/info"
    GMS_APPLIANCE_PRECONFIGURATION = "gms/appliance/preconfiguration"
    GMS_APPLIANCE_PRECONFIGURATION_ID = "gms/appliance/preconfiguration?preconfigId=%s"
    GMS_PRECONFIGURATION_VALIDATION = "gms/appliance/preconfiguration/validate"
    GMS_PRECONFIGURATION_APPLY_TEMPLATE = "gms/appliance/preconfiguration/apply?preconfigId=%d&nePk=%s"
    GMS_PRECONFIGURATION_ID_APPLY = "gms/appliance/preconfiguration/apply?preconfigId=%s"
    GMS_PRECONFIGURATION_APPLY_DISCOVERED = "gms/appliance/preconfiguration/apply/discovered?preconfigId=%s&discoveredId=%s"
    GMSSERVER_BRIEFINFO='gmsserver/briefInfo'
    GMS_APPLIANCEWIZARD_APPLY_ID = "gms/applianceWizard/apply?nePk=%s"
    GMS_BACKUP_CONFIG = "gms/backup/config"
    GMS_GROUP = "gms/group"
    GMS_GROUP_NEW = "gms/group/new"
    GMS_GROUP_DELETE = "gms/group?id=%s"
    GMS_HOSTNAME = "gmsHostname"
    GMS_INTERFACELABELS = "gms/interfaceLabels?active=true"
    GMS_INTERFACELABELS_WAN = "gms/interfaceLabels?type=wan&active=true"
    GMS_INTERFACELABELS_LAN = "gms/interfaceLabels?type=lan&active=true"
    GMS_INTERFACElABELS_DEPENDENCY = "gms/interfaceLabels?deleteDependencies=true"
    GMS_INTERNALSUBNETS = "gms/internalSubnets"
    GMS_INTERNALSUBNETS2 = "gms/internalSubnets2"
    GMS_IPSLA = "gms/ipslaRuleDestination"
    GMS_IPSLA_MANAGER = "appliance/rest?nePk=%s&url=ipsla/config/managers"
    IPSLA_STATE_MANAGERS = "ipsla/state/managers?nePk=%s&_="
    GMS_JOB = "gms/job"
    GMS_OVERLAYS_ASSOCIATION = "gms/overlays/association"
    GMS_OVERLAYS_REMOVE = "gms/overlays/association/remove"
    GMS_OVERLAYS_ASSOCIATION_ID_NEPK = "gms/overlays/association?overlayId=%s&nePk=%s"
    GMS_OVERLAYS_CONFIG = "gms/overlays/config"
    GMS_OVERLAYS_CONFIG_REGION = "gms/overlays/config/regions"
    GMS_OVERLAYS_CONFIG_ID = "gms/overlays/config?overlayId=%s"
    GMS_OVERLAYS_CONFIG_OVERLAY_ID = "gms/overlays/config?overlayId=%s"
    GMS_OVERLAYS_MANAGER_SETTINGS = "overlayManagerProperties"
    GMS_OVERLAYS_PRIORITY = "gms/overlays/priority"
    GMS_PORTFORWARDING = "appliance/rest?nePk=%s&url=portForwarding"
    GMS_PORTFORWARDING2 = "appliance/rest?nePk=%s&url=portForwarding2"
    GMS_TUNNEL_GROUPS = "gms/tunnelGroups/config"
    GMS_TUNNEL_GROUPS_ID = "gms/tunnelGroups/config/%s"
    GMS_TUNNEL_GROUPS_ASSOCIATION = "gms/tunnelGroups/association"
    GMS_TUNNEL_GROUPS_ASSOCIATION_ID_NEPK = "gms/tunnelGroups/association/%s/%s"
    GMS_TUNNEL_GROUPS_PROPERTIES = "gms/tunnelGroups/properties"
    GMS_VERSIONS = "gms/versions"
    GMS_REMOTE_AUTH = "gmsRemoteAuth"
    GMS_REALTIMESTATS = "realtimeStats?nePk=%s"
    GMS_REALTIMESTATS_NEPK = "realtimeStats?nePk=%s"

    GMS_GMSREGISTRATION2 = "gms/gmsRegistration2"
    GMS_WAN_FLOW = "flow/flowDetails2?nePk=1.NE"
    HAGROUPS = "haGroups"
    CLUSTER_INIT_EDGEHA = "cluster/initForEdgeHA"
    HOSTNAME = "hostname/%s"
    HPE_ARUBA_NETWORKING_CENTRAL = "enableUnifiedFabric"
    INTERFACELABELS_NEPK = "interfaceLabels?nePk=%s"
    INTERFACESTATE_NEPK = "interfaceState?cached=false&nePk=%s"
    LICENSE_PORTAL_APPLIANCE = "license/portal/appliance"
    LICENSE_PORTAL_APPLIANCE_GRANT_NEPK = "license/portal/appliance/grant?nePk=%s"
    LICENSE_PORTAL_APPLIANCE_REVOKE_NEPK = "license/portal/appliance/revoke?nePk=%s"
    LICENSE_PORTAL_APPLIANCE_TOKEN_NEPK = "license/portal/appliance/license/token?nePk=%s"
    LICENSE_PORTAL_EC_NEPK = "license/portal/ec?nePk=%s"
    LICENSE_VX = "license/vx"
    LOOPBACK_ORCH = "loopbackOrch"
    NAT_MAP_DYNAMIC_NEID = "natMapsDynamic?nePk=%s&cached=false"
    NAT = "nat?nePk=%s&cached=false"
    NAT_POOLS = "nat/natPools?nePk=%s&cached=false"
    MAINTENANCEMODE = "maintenanceMode"
    NOTIFICATION="notification"
    PORTPROFILES_CONFIG = "portProfiles/config"
    PORTPROFILES_CONFIG_ID = "portProfiles/config?id=%s"
    PEER_PRIORITY2 = "appliance/rest?nePk=%s&url=peerPriorityList2/config"
    REACHABILITY_APPLIANCE_ID = "reachability/appliance?nePk=%s"
    ROLES = "roles"
    SESSION_ACTIVESESSIONS = "session/activeSessions"
    SPPORTAL_CONFIG = "spPortal/config"
    SPPORTAL_CONNECTIVITY = "spPortal/connectivity"
    SPPORTAL_REGISTRATION = "spPortal/registration"
    SPPORTAL_START_REGISTER_UUID_SERVICE = "spPortal/startRegisterUuidService"
    SPPORTAL_STATUS = "spPortal/status"
    SPPORTAL_COMPOUND_CLASSIFICATION = "spPortal/compoundClassification"
    SPPORTAL_PORTPROTOCOL_CLASSIFICATION = "spPortal/portProtocolClassification"
    SPPORTAL_COMPOUND_CLASSIFICATION_INFO = "spPortal/compoundClassification/info"
    SPPORTAL_GET_REMOTE_ACCESS_INFO = "spPortal/getRemoteAccessInfo"
    SQLEXECUTION = "sqlExecution"
    SUBNET_CONFIG = "subnets/configured?nePk=%s"
    SUBNETS_FALSE_NEPK = "subnets?cached=false&nePk=%s"
    SUBNETS_ALL_FALSE_NEPK = "subnets/all?cached=false&nePk=%s"
    SUBNETS_OPTIONS = "subnets/setSubnetSharingOptions?nePk=%s"
    SUBNETS_TRUE = "subnets?cached=true&nePk=%s"
    SUBNETS_FALSE = "subnets?cached=false&nePk=%s"
    STATS_COLLECTION = "gms/statsCollection"
    STATS_AGGREGATE_LAST_RECORD_TIMESTAMP = "stats/aggregate/lastRecordTimestamp?granularity=%s&type=%s"
    TEMPLATE_TEMPLATEGROUPS = "template/templateGroups"
    DEFAULT_TEMPLATE_TEMPLATEGROUPS = "template/templateGroups?templateGroup=%s"
    TEMPLATE_SELECTION_TEMPLATEGROUPS = "template/templateSelection?templateGroup=%s"
    TEMPLATE_APPLY_TEMPLATEGROUPS = "template/templateApply/%s/%s/userApps"
    TEMPLATE_CREATE = "template/templateCreate"
    THIRDPARTYSERVICES_ZSCALER_ASSOCIATION = "thirdPartyServices/zscaler/applianceAssociation"
    THIRDPARTYSERVICES_ZSCALER_CONFIGURATION = "thirdPartyServices/zscaler/configuration"
    THIRDPARTYSERVICES_ZSCALER_CONNECTIVITY = "thirdPartyServices/zscaler/connectivity"
    THIRDPARTYSERVICES_ZSCALER_LOCATIONCONFIG = "thirdPartyServices/zscaler/locationConfig"
    THIRDPARTYSERVICES_ZSCALER_ORCHESTRATEGATEWAYOPTIONS = "thirdPartyServices/zscaler/orchestrateGatewayOptions"
    THIRDPARTYSERVICES_ZSCALER_POLLINGINTERVAL = 'thirdPartyServices/zscaler/pollingInterval'
    THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION = "thirdPartyServices/zscaler/subscription"
    THIRDPARTYSERVICES_ZSCALER_VPNLOCATIONENDPOINTEXCEPTIONSETTING = "thirdPartyServices/zscaler/vpnLocationEndpointExceptionSetting"
    THIRDPARTYSERVICES_ZSCALER_PAUSEORCHESTRATION = "thirdPartyServices/zscaler/pauseOrchestration"
    THIRDPARTYSERVICES_ZSCALER_REMOTEENDPOINTEXCEPTION = "thirdPartyServices/zscaler/remoteEndpointException?nePk=%s&labelId=%s"
    THIRDPARTYSERVICES_ZSCALER_GATEWAYOPTIONSAPPLIANCE = "thirdPartyServices/zscaler/gatewayOptionsAppliance"
    THIRDPARTYSERVICES_ZSCALER_IPSLASETTING = "thirdPartyServices/zscaler/ipslaSetting"
    THIRDPARTYSERVICES_ZSCALER_IPSLARULE = "thirdPartyServices/zscaler/ipslaRuleDestination"
    THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING ="thirdPartyServices/zscaler/interfaceTunnelSetting"
    THIRDPARTYSERVICES_AZURE_SUBSCRIPTION = "thirdPartyServices/azure/subscription"
    THIRDPARTYSERVICES_AZURE_CONNECTIVITY = "thirdPartyServices/azure/connectivity"
    THIRDPARTYSERVICES_AZURE_STATUS = "thirdPartyServices/azure/connectionStatus?nePk=%s"
    THIRDPARTYSERVICES_AZURE_INTERFACES = "thirdPartyServices/azure/interfaces"
    THIRDPARTYSERVICES_AZURE_VIRTUALWAN = "thirdPartyServices/azure/virtualWanAssociation"
    THIRDPARTYSERVICES_GMS_VTI_CIDR = "gms/vti/cidr"
    THIRDPARTYSERVICES_BGP_ASN = "gms/bgp/asn/range"
    #THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS = "tunnels2/passThrough/%s?limit=5&matchingAlias=ThirdParty&&&&&&&&&&&&&&"
    THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS = "tunnels2/passThrough?nePk=%s&limit=100"
    THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS_ALL_APPLIANCES = "tunnels2/passThrough?limit=100"
    THIRDPARTYSERVICES_AZURE_CONFIGURATION="thirdPartyServices/azure/azureconfigurations"
    THIRDPARTYSERVICES_TUNNEL_SETTING = "thirdPartyServices/azure/tunnelSetting"
    THIRDPARTYSERVICES_PAUSE_ORCHESTRATION = "thirdPartyServices/azure/pauseOrchestration"
    THIRDPARTYSERVICES_SERVICE_PROVIDERS = "thirdPartyServices/serviceOrchestration/serviceProviders"
    THIRDPARTYSERVICES_SERVICE_ID_TO_NAME = "thirdPartyServices/serviceOrchestration/serviceIdToName"
    THIRDPARTYSERVICES_ALL_REMOTE_END_POINTS_OF_SERVICE_ID = "thirdPartyServices/serviceOrchestration/remoteEndpoints?serviceId=%s"
    THIRDPARTYSERVICES_ADD_REMOTE_ENDPOINT_TO_SERVICE_ID = "thirdPartyServices/serviceOrchestration/remoteEndpoints/addEndpoints?serviceId=%s"
    THIRDPARTYSERVICES_REMOTE_ENDPINT_ASSOCIATIONS = "thirdPartyServices/serviceOrchestration/remoteEndPointAssociations?serviceId=%s"
    THIRDPARTYSERVICES_ADD_INTERFACE_LABELS_TO_SERVICE_ID = "thirdPartyServices/serviceOrchestration/interfaces?serviceId=%s"
    THIRDPARTYSERVICES_IPSLA_SETTINGS_TO_SERVICE_ID = "thirdPartyServices/serviceOrchestration/ipslaSetting?serviceId=%s"
    THIRDPARTYSERVICES_TUNNEL_CONNECTION_STATUS = "thirdPartyServices/serviceOrchestration/serviceConfigurationEntries?serviceId=%s"
    THIRDPARTYSERVICES_PAUSE_RESUME_ORCHESTRATION = "thirdPartyServices/serviceOrchestration/pauseOrchestration?serviceId=%s"
    #THIRDPARTYSERVICES_TUNNEL_SETTING = "thirdPartyServices/serviceOrchestration/tunnelSetting?serviceId=%s"
    THIRDPARTYSERVICES_BIO_SERVICES = "gms/thirdPartyServices"
    THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION = "thirdPartyServices/arubaCentral/subscription"
    THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION_DELETE="thirdPartyServices/arubaCentral/subscription"
    THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO="thirdPartyServices/arubaCentral/sitesMapping"
    THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING="thirdPartyServices/arubaCentral/sitesMapping?nePk=%s"
    THIRDPARTYSERVICES_ARUBACENTRAL_STATUS="thirdPartyServices/arubaCentral/connectivity"
    THIRDPARTYSERVICES_HPE_SSE_CONNECTIVITY = 'thirdPartyServices/axis/connectivity'
    THIRDPARTYSERVICES_HPE_SSE_SUBSCRIPTION = 'thirdPartyServices/axis/subscription'
    THIRDPARTYSERVICES_HPE_SSE_POLLINGINTERVAL = 'thirdPartyServices/axis/pollingInterval'
    THIRDPARTYSERVICES_HPE_SSE_INTERFACES = 'thirdPartyServices/axis/interfaces'
    THIRDPARTYSERVICES_HPE_SSE_TUNNELSETTINGS = 'thirdPartyServices/axis/tunnelSettings'
    THIRDPARTYSERVICES_HPE_SSE_ASSOCIATION = 'thirdPartyServices/axis/applianceAssociation'
    THIRDPARTYSERVICES_HPE_SSE_IPSLARULE = "thirdPartyServices/axis/ipslaRuleDestination"
    THIRDPARTYSERVICES_HPE_SSE_IPSLASETTING = 'thirdPartyServices/axis/ipslaSetting'
    THIRDPARTYSERVICES_HPE_SSE_CLUSTERNAME = "appliance?nePk=%s"
    THIRDPARTYSERVICES_HPE_SSE_LOCATION="thirdPartyServices/axis/locations"
    THIRDPARTYSERVICES_HPE_SSE_SUBLOCATION="thirdPartyServices/axis/subLocationConfig"
    THIRDPARTYSERVICES_HPE_SSE_POPOVERRIDE_GET="thirdPartyServices/axis/popOverride"
    THIRDPARTYSERVICES_HPE_SSE_POPOVERRIDE_SET="thirdPartyServices/axis/popOverride?nePk=%s" \
                                              "&labelId=%s"
    VIRTUALIF_VTI = "virtualif/vti?nePk=%s&cached=true"
    THIRDPARTYSERVICES_AWSTGNM_SUBSCRIPTION = "thirdPartyServices/awstgnm/subscription"
    THIRDPARTYSERVICES_AWSTGNM_CONNECTIVITY = "thirdPartyServices/awstgnm/connectivity"
    THIRDPARTYSERVICES_AWSTGNM_AWSCONFIGURATIONS = "thirdPartyServices/awstgnm/awsconfigurations"
    THIRDPARTYSERVICES_AWSTGNM_INTERFACES = "thirdPartyServices/awstgnm/interfaces"
    THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR = "thirdPartyServices/awstgnm/vti/cidr"
    THIRDPARTYSERVICES_AWSTGNM_ZONE = "thirdPartyServices/awstgnm/zone"
    THIRDPARTYSERVICES_AWSTGNM_TUNNEL_SETTING = "thirdPartyServices/awstgnm/tunnelSetting"
    THIRDPARTYSERVICES_AWSTGNM_TGW_ASSOCIATION = "thirdPartyServices/awstgnm/tgwAssociation"
    THIRDPARTYSERVICES_AWSTGNM_GLOBAL_NET_TGW_ASSOCIATION = "thirdPartyServices/awstgnm/globalNetworkToTransitGatewayAssociation"
    THIRDPARTYSERVICES_AWSTGNM_TGW_ID_TO_NAME = "thirdPartyServices/awstgnm/tgwIdToName"
    THIRDPARTYSERVICES_AWSTGNM_VTI_CIDR_SUBNETS = "thirdPartyServices/awstgnm/vti/cidr/subnets?reserved=true"
    THIRDPARTYSERVICES_AWSTGNM_CONNECTION_STATUS = "thirdPartyServices/awstgnm/connectionStatus?nePk=%s"
    THIRDPARTYSERVICES_AWSTGNM_ZONE_FOR_DEFAULT_SEGMENT = "thirdPartyServices/awstgnm/zoneForDefaultSegment"
    THIRDPARTYSERVICES_AWSTGNM_AWS_SEGMENTS = "thirdPartyServices/awstgnm/awsSegments"
    THIRDPARTYSERVICES_AWSTGNM_AWS_ARTIFACTS = "thirdPartyServices/awstgnm/awsArtifacts"
    THIRDPARTYSERVICES_AWSTGNM_AWS_APPLIANCE_ARTIFACT_CONFIG = "thirdPartyServices/awstgnm/awsApplianceArtifactConfig"
    THIRDPARTYSERVICES_AWSTGNM_REGION_ID_AND_NAME_MAPPING = "thirdPartyServices/awstgnm/regionIdAndNameMapping"
    THIRDPARTYSERVICES_AWSTGNM_AWS_PAUSE_ORCHESTRATION = "thirdPartyServices/awstgnm/pauseOrchestration"
    BGP_STATE_ALL_VRFS = "bgp/state/allVrfs?nePk=%s"
    BGP_STATE_ALL_VRFS_NEIGHBOR = "bgp/config/allVrfs/neighbor?fromGms=false&nePk=%s"
    USER_APPS = "appliance/rest?nePk=%s&url=userApps"
    UPGRADEAPPLIANCES = "upgradeAppliances"
    USERS = "users"
    GMS_LOG_LEVEL = "logger"
    PROXY_CONFIG = "debugFiles/proxyConfig"
    PAUSEORCHESTRATION = "pauseOrchestration"
    APPLICATION_GROUP = "application/builtin"
    APP_DEFINITION_COMPOUND_GET = "applicationDefinition?base=compoundClassification&resourceKey=userDefined"
    APP_DEFINITION_COMPOUND_POST = "applicationDefinition/compoundClassification?id=%s"
    APP_DEFINITION_COMPOUND_DELETE = "applicationDefinition/compoundClassification?id=%s"
    APP_DEFINITION_PORT_PROTOCOL_CONFIG = "applicationDefinition/portProtocolClassification?port=%s&protocol=%s"
    APP_DEFINITION_PORT_PROTOCOL_DELETE = "applicationDefinition/portProtocolClassification?port=%s&protocol=%s"
    APP_DEFINITION_PORT_PROTOCOL_GET = "applicationDefinition?base=portProtocolClassification&resourceKey=userDefined&_=%s"
    APP_DEFINITION_PORT_PROTOCOL_GET2 = "applicationDefinition?base=portProtocolClassification&resourceKey=userDefined"
    APP_DEFINITION_DOMAIN_NAME_GET = "applicationDefinition?base=dnsClassification&resourceKey=%s"
    APP_DEFINITION_DOMAIN_NAME_POST = "applicationDefinition/dnsClassification?domain=%s"
    APP_DEFINITION_DOMAIN_NAME_DELETE = "applicationDefinition/dnsClassification?domain=%s"
    APP_DEFINITION_DOMAIN_NAME_POST2 = "applicationDefinition/dnsClassification2/domain"
    APP_DEFINITION_DOMAIN_NAME_DELETE2 = "applicationDefinition/dnsClassification2/deleteDomain"                                                                            
    APP_DEFINITION_ADDRESS_MAP_GET = "applicationDefinition/ipIntelligenceClassification?resourceKey=%s"
    APP_DEFINITION_ADDRESS_MAP_POST = "applicationDefinition/ipIntelligenceClassification?ipStart=%s&ipEnd=%s"
    APP_DEFINITION_DPI_GET = "applicationDefinition/meterFlowClassification%s"
    APP_DEFINITION_COMPOUND_REORDER_POST = "applicationDefinition/compoundClassification/reorder"
    APP_DEFINITION_COMPOUND_WILDCARD_POST = "applicationDefinition/applications/wildcard"
    APP_DEFINITION_METER_FLOW_GET = "applicationDefinition/meterFlowClassification?resourceKey=userDefined"
    APP_DEFINITION_METER_FLOW_POST = "applicationDefinition/meterFlowClassification?flowType=MF&mid=113"
    APP_GROUPS_TAGS_ALL = "spPortal/applicationTags"
    APP_GROUPS_TAGS_USER_DEFINITION = "applicationDefinition/applicationTags%s"
    APP_GROUPS_TAGS_USER_DEFINITION_POST = "applicationDefinition/applicationTags"
    ALLVRFZONES = "zones?allVRFZones=true"
    ZONES_EE_ENABLE = "zones/eeEnable"
    TEMPLATE_APP_ASSOCIATE = "template/applianceAssociation/"
    TEMPLATE_APP_ASSOCIATE_NEPK = "template/applianceAssociation?nePk=%s"
    APP_SYSTEM_DEPLOY_INFO = "systemInfo/system?nePk=%s?cached=false"
    OVERLAY_SERVICE = "gms/services"
    SCHED_TIMEZONE = "gms/scheduleTimezone"
    ZONES = "zones?deleteDependencies=true"
    ZONES_GET = "zones?allVRFZones=true"
    ZONES_NEXT_ID = "zones/nextId"
    ZONES_NEXTID = "zones/nextId"
    STATS = "stats/aggregate/topTalkers?top=25&startTime=%s&endTime=%s&overlay=0"
    ZONES1 = "zones"
    ACTION_CANCEL = "/action/cancel"
    ACTION_INPROGRESS = "/action/inProgress"
    ACTION_STATUS = "/action/status"
    APPLIANCE_APPROVED = "/appliance/approved"
    APPLIANCE_CHANGEPASSWORD = "/appliance/changePassword"
    APPLIANCE_CPUSTAT_HISTORICAL_CANCELFETCH = "/appliance/cpustat/historical/cancelfetch"
    APPLIANCE_CPUSTAT_HISTORICAL_FETCH = "/appliance/cpustat/historical/fetch"
    APPLIANCE_CPUSTAT_HISTORICAL_ISFETCHINPROGRESS = "/appliance/cpustat/historical/isfetchinprogress"
    APPLIANCE_CPUSTAT_HISTORICAL_MAXTIMESTAMP = "/appliance/cpustat/historical/maxtimestamp"
    APPLIANCE_CUSTOMTAGMETA = "/appliance/customTagMeta"
    APPLIANCE_DISCOVERED_DELETE = "/appliance/discovered/delete"
    APPLIANCE_DISCOVERED_DENY = "/appliance/discovered/deny"
    APPLIANCE_DISCOVERED_UPDATE = "/appliance/discovered/update"
    APPLIANCE_DNSCACHE_CONFIG = "/appliance/dnsCache/config"
    APPLIANCE_HAPEERMETA = "/appliance/haPeerMeta"
    APPLIANCE_INTERFACE_BRIDGE = "/appliance/interface/bridge"
    APPLIANCE_INTERFACEMETA = "/appliance/interfaceMeta"
    APPLIANCE_PEERPRIORITYLIST = "/appliance/peerPriorityList"
    APPLIANCE_PPPOELIST = "/appliance/pppoeList"
    APPLIANCE_QUEUEDFORDELETION = "/appliance/queuedForDeletion"
    APPLIANCE_RESTORE = "/appliance/restore"
    APPLIANCE_RESTORE_BULK = "/appliance/restore/bulk"
    APPLIANCE_RESTORE_STATUS = "/appliance/restore/status"
    APPLIANCE_SAVECHANGES = "/appliance/saveChanges"
    APPLIANCE_SCALARS = "/appliance/scalars"
    APPLIANCE_SHELL_SHELLACCESSSETTING = "/appliance/shell/shellAccessSetting"
    APPLIANCE_STATSCONFIG_DEFAULT = "/appliance/statsConfig/default"
    APPLIANCE_ZONELISTMETA = "/appliance/zoneListMeta"
    ACTION = "/action"
    ACLS = "/acls"
    APPLICATION = "/application"
    APPLICATION_USERDEFINEDembarked = "/application/userDefined"
    APPLICATION_USERDEFINEDCONFIG = "/application/userDefinedConfig"
    APPLICATIONDEFINITION_APPEXPRESSAPPCONFIG = "/applicationDefinition/appExpressAppConfig"
    APPLICATIONDEFINITION_APPEXPRESSGROUP_ASSOCIATION = "/applicationDefinition/appExpressGroup/association"
    APPLICATIONDEFINITION_APPEXPRESSGROUP_CONFIG = "/applicationDefinition/appExpressGroup/config"
    APPLICATIONDEFINITION_APPLICATIONTAGS = "/applicationDefinition/applicationTags"
    APPLICATIONDEFINITION_APPLICATIONTAGS_WILDCARD = "/applicationDefinition/applicationTags/wildcard"
    APPLICATIONDEFINITION_APPLICATIONS_WILDCARD = "/applicationDefinition/applications/wildcard"
    APPLICATIONDEFINITION_AUTOUPDATES = "/applicationDefinition/autoUpdates"
    APPLICATIONDEFINITION_COMPOUNDCLASSIFICATION = "/applicationDefinition/compoundClassification"
    APPLICATIONDEFINITION_COMPOUNDCLASSIFICATION_REORDER = "/applicationDefinition/compoundClassification/reorder"
    APPLICATIONDEFINITION_DNSCLASSIFICATION = "/applicationDefinition/dnsClassification"
    APPLICATIONDEFINITION_DNSCLASSIFICATION2_DELETEDOMAIN = "/applicationDefinition/dnsClassification2/deleteDomain"
    APPLICATIONDEFINITION_DNSCLASSIFICATION2_DOMAIN = "/applicationDefinition/dnsClassification2/domain"
    APPLICATIONDEFINITION_IPINTELLIGENCECLASSIFICATION = "/applicationDefinition/ipIntelligenceClassification"
    APPLICATIONDEFINITION_IPINTELLIGENCECONFIDENCE = "/applicationDefinition/ipIntelligenceConfidence"
    APPLICATIONDEFINITION_METERFLOWCLASSIFICATION = "/applicationDefinition/meterFlowClassification"
    APPLICATIONDEFINITION_PORTPROTOCOLCLASSIFICATION = "/applicationDefinition/portProtocolClassification"
    APPLICATIONDEFINITION_SAASCLASSIFICATION = "/applicationDefinition/saasClassification"
    APPLICATIONDEFINITION_UPDATEDTIME = "/applicationDefinition/updatedTime"
    APPLICATIONDEFINITION = "/applicationDefinition"
    APPLICATIONGROUPS = "/applicationGroups"
    APPLICATIONTRENDS = "/applicationTrends"
    AUTHRADIUSTACACS = "/authRadiusTacacs"
    AUTHENTICATION_ADVANCEPROPERTIES = "/authentication/advanceProperties"
    AUTHENTICATION_JWT = "/authentication/jwt"
    AUTHENTICATION_LOGINSTATUS = "/authentication/loginStatus"
    AUTHENTICATION_LOGINTOKEN = "/authentication/loginToken"
    AUTHENTICATION_OAUTH_REDIRECT = "/authentication/oauth/redirect"
    AUTHENTICATION_OAUTH_STATETOKEN = "/authentication/oauth/stateToken"
    AUTHENTICATION_ORCHESTRATORRANDOMIZER = "/authentication/orchestratorRandomizer"
    AUTHENTICATION_PASSWORD_VALIDATION = "/authentication/password/validation"
    AUTHENTICATION_SAML2_CONSUME = "/authentication/saml2/consume"
    AUTHENTICATION_SAML2_LOGOUT = "/authentication/saml2/logout"
    AUTHENTICATION_USERAUTHTYPE = "/authentication/userAuthType"
    AUTHENTICATION_USERAUTHTYPETOKEN = "/authentication/userAuthTypeToken"
    AUTOTUNEDPROPERTIES = "/autoTunedProperties"
    AVAILABILITY_HEALTH = "/availability/health"
    AVAILABILITY_TIMESETTINGS = "/availability/timeSettings"
    AVCMODE = "/avcMode"
    BFD_CONFIG_VRFS = "/bfd/config/vrfs"
    BFD_STATE_VRFS = "/bfd/state/vrfs"
    BGP_CONFIG_ALLVRFS_SYSTEM = "/bgp/config/allVrfs/system"
    BGP_CONFIG_NEIGHBOR = "/bgp/config/neighbor"
    BRIDGEGROUPS = "/bridgeGroups"
    BRIDGEINTERFACE_STATE = "/bridgeInterface/state"
    BUILTINPOLICIES = "/builtInPolicies"
    BRANDCUSTOMIZATION_IMAGE = "/brandCustomization/image"
    BYPASS = "/bypass"
    CACHE_BUILTINAPPS = "/cache/builtinApps"
    CACHE_SYNCSTATE = "/cache/syncState"
    CACHE_USERAPPS = "/cache/userApps"
    CLOUDAPPLICATIONS_CONFIG = "/cloudApplications/config"
    CLOUDAPPLICATIONS_MONITOR = "/cloudApplications/monitor"
    CLOUDDEPLOYMENT_AWS_ACCOUNTS = "/cloudDeployment/aws/accounts"
    CLOUDDEPLOYMENT_AWS_EDGECONNECTS = "/cloudDeployment/aws/edgeconnects"
    CLOUDDEPLOYMENT_AWS_EDGECONNECTS_CLOUD_RESOURCES = "/cloudDeployment/aws/edgeconnects/cloud-resources"
    CLOUDDEPLOYMENT_AWS_EDGECONNECTS_DEPLOY_STATUS = "/cloudDeployment/aws/edgeconnects/deploy-status"
    CLOUDDEPLOYMENT_AWS_EDGECONNECTS_INSTANCE = "/cloudDeployment/aws/edgeconnects/instance"
    CLOUDDEPLOYMENT_AWS_EDGECONNECTS_LOG = "/cloudDeployment/aws/edgeconnects/log"
    CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS = "/cloudDeployment/azure-nva/edgeconnects"
    CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS_CLOUD_RESOURCES = "/cloudDeployment/azure-nva/edgeconnects/cloud-resources"
    CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS_DEPLOY_STATUS = "/cloudDeployment/azure-nva/edgeconnects/deploy-status"
    CLOUDDEPLOYMENT_AZURE_NVA_EDGECONNECTS_LOG = "/cloudDeployment/azure-nva/edgeconnects/log"
    CLOUDDEPLOYMENT_AZURE_ACCOUNTS = "/cloudDeployment/azure/accounts"
    CLOUDDEPLOYMENT_AZURE_EDGECONNECTS = "/cloudDeployment/azure/edgeconnects"
    CLOUDDEPLOYMENT_AZURE_EDGECONNECTS_CLOUD_RESOURCES = "/cloudDeployment/azure/edgeconnects/cloud-resources"
    CLOUDDEPLOYMENT_AZURE_EDGECONNECTS_DEPLOY_STATUS = "/cloudDeployment/azure/edgeconnects/deploy-status"
    CLOUDDEPLOYMENT_AZURE_EDGECONNECTS_INSTANCE = "/cloudDeployment/azure/edgeconnects/instance"
    CLOUDDEPLOYMENT_AZURE_EDGECONNECTS_LOG = "/cloudDeployment/azure/edgeconnects/log"
    CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER = "/cloudDeployment/azure/load-balancer"
    CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER_CLOUD_RESOURCES = "/cloudDeployment/azure/load-balancer/cloud-resources"
    CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER_DEPLOY_STATUS = "/cloudDeployment/azure/load-balancer/deploy-status"
    CLOUDDEPLOYMENT_AZURE_LOAD_BALANCER_LOG = "/cloudDeployment/azure/load-balancer/log"
    CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER = "/cloudDeployment/azure/route-server"
    CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER_CLOUD_RESOURCES = "/cloudDeployment/azure/route-server/cloud-resources"
    CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER_DEPLOY_STATUS = "/cloudDeployment/azure/route-server/deploy-status"
    CLOUDDEPLOYMENT_AZURE_ROUTE_SERVER_LOG = "/cloudDeployment/azure/route-server/log"
    CLOUDDEPLOYMENT_GCP_ACCOUNTS = "/cloudDeployment/gcp/accounts"
    CLOUDDEPLOYMENT_GCP_EDGECONNECTS = "/cloudDeployment/gcp/edgeconnects"
    CLOUDDEPLOYMENT_GCP_EDGECONNECTS_CLOUD_RESOURCES = "/cloudDeployment/gcp/edgeconnects/cloud-resources"
    CLOUDDEPLOYMENT_GCP_EDGECONNECTS_DEPLOY_STATUS = "/cloudDeployment/gcp/edgeconnects/deploy-status"
    CLOUDDEPLOYMENT_GCP_EDGECONNECTS_INSTANCE = "/cloudDeployment/gcp/edgeconnects/instance"
    CLOUDDEPLOYMENT_GCP_EDGECONNECTS_LOG = "/cloudDeployment/gcp/edgeconnects/log"
    CLUSTER = "/cluster"
    CLUSTER_ALARMCOUNT = "/cluster/alarmCount"
    CLUSTER_PROFILEMAPPING = "/cluster/profileMapping"
    CLUSTER_PROFILES = "/cluster/profiles"
    CONFIGREPORTDISK = "/configReportDisk"
    CONFIGURATIONLIMIT = "/configurationLimit"
    CONNECTORS = "/connectors"
    CUSTOMAPPLIANCETAGS = "/customApplianceTags"
    CUSTOMCERT = "/customCert"
    CUSTOMCERT_APPLIANCECONNECTIVITY = "/customCert/applianceConnectivity"
    CUSTOMCERT_ORCHESTRATORCONNECTIVITY = "/customCert/orchestratorConnectivity"
    CUSTOMCERT_VERIFY = "/customCert/verify"
    DBPARTITION = "/dbPartition"
    DBPARTITION_INFO = "/dbPartition/info"
    DEBUGFILES = "/debugFiles"
    DEBUGFILES_CANCEL = "/debugFiles/cancel"
    DEBUGFILES_DELETE = "/debugFiles/delete"
    DEBUGFILES_PROXYCONFIG = "/debugFiles/proxyConfig"
    DEBUGSTATS = "/debugStats"
    DEPLOYMENT = "/deployment"
    DEPLOYMENT_VALIDATEDISCOVERED = "/deployment/validateDiscovered"
    DHCPCONFIG_DHCPSETTINGS = "/dhcpConfig/dhcpSettings"
    DHCPCONFIG_PROFILER = "/dhcpConfig/profiler"
    DHCPCONFIG_RELAY = "/dhcpConfig/relay"
    DHCPCONFIG_REMOTESUBNETS = "/dhcpConfig/remoteSubnets"
    DHCPCONFIG_RESERVATION = "/dhcpConfig/reservation"
    DHCPCONFIG_RESERVATIONS = "/dhcpConfig/reservations"
    DHCPCONFIG_RESERVATIONS_GMS = "/dhcpConfig/reservations/gms"
    DHCPCONFIG_RESET = "/dhcpConfig/reset"
    DHCPCONFIG_SCOPE = "/dhcpConfig/scope"
    DHCPCONFIG_SERVICE = "/dhcpConfig/service"
    DHCPCONFIG_UTILIZATIONTHRESHOLD = "/dhcpConfig/utilizationThreshold"
    DNSINFO = "/dnsInfo"
    DNSINFO_STATE = "/dnsInfo/state"
    DNATMAPS = "/dnatMaps"
    DISKINFO = "/diskInfo"
    EDGE_HA_GROUPS = "/edge-ha/groups"
    EST_CONFIG = "/est/config"
    EXCEPTION_TUNNEL_DELETEBYIDS = "/exception/tunnel/deleteByIds"
    FASTWSFAILOVER_FAILOVERMODEONAPPLIANCE = "/fastWsFailover/failoverModeOnAppliance"
    FASTWSFAILOVER_LASTMESSAGERECEIVED = "/fastWsFailover/lastMessageReceived"
    FASTWSFAILOVER_MODE = "/fastWsFailover/mode"
    FASTWSFAILOVER_MODE_ACTIVE = "/fastWsFailover/mode/active"
    FASTWSFAILOVER_PORTALREDIRECTION = "/fastWsFailover/portalRedirection"
    FILECREATION_FINEUPLOADER = "/fileCreation/fineUploader"
    FLOW_FLOWDETAILS = "/flow/flowDetails"
    FLOW_FLOWOPTIMIZATION = "/flow/flowOptimization"
    FLOW_FLOWRECLASSIFICATION = "/flow/flowReClassification"
    FLOW_FLOWWARNING = "/flow/flowWarning"
    GMS_ADVANCEDPROPERTIES_METADATA = "/gms/advancedProperties/metadata"
    GMS_APPLIANCE_PRECONFIGURATION_APPLIANCE = "/gms/appliance/preconfiguration/appliance"
    GMS_APPLIANCE_PRECONFIGURATION_DEFAULT = "/gms/appliance/preconfiguration/default"
    GMS_APPLIANCE_PRECONFIGURATION_FINDMATCH = "/gms/appliance/preconfiguration/findMatch"
    GMS_APPLIANCECRASHHISTORY = "/gms/applianceCrashHistory"
    GMS_BACKUP = "/gms/backup"
    GMS_BACKUP_EXPORTTEMPLATE = "/gms/backup/exportTemplate"
    GMS_BACKUP_TESTCONNECTION = "/gms/backup/testConnection"
    GMS_DISCOVERY = "/gms/discovery"
    GMS_DYNAMICTOPOLOGYCONFIG = "/gms/dynamicTopologyConfig"
    GMS_GMSREGISTRATION = "/gms/gmsRegistration"
    GMS_GRNODE = "/gms/grNode"
    GMS_GRNODE_FORNEPK = "/gms/grNode/forNePk"
    GMS_GROUP_ROOT = "/gms/group/root"
    GMS_HTTPSCERTIFICATE = "/gms/httpsCertificate"
    GMS_HTTPSCERTIFICATE_VALIDATION = "/gms/httpsCertificate/validation"
    GMS_IPALLOWLIST_DROPS = "/gms/ipAllowList/drops"
    GMS_IPALLOWLIST_EXTERNAL = "/gms/ipAllowList/external"
    GMS_IPALLOWLIST_USESOCKETIP = "/gms/ipAllowList/useSocketIP"
    GMS_JOB_DEBUG = "/gms/job/debug"
    GMS_JOB_HISTORICAL = "/gms/job/historical"
    GMS_JOB_REPORTVIEWPORT = "/gms/job/reportViewport"
    GMS_JOB_STOP = "/gms/job/stop"
    GMS_OVERLAYS_CONFIG_MAXNUMOFOVERLAYS = "/gms/overlays/config/maxNumOfOverlays"
    GMS_PERMISSIONS = "/gms/permissions"
    GMS_SESSION_TIMEOUT = "/gms/sessionTimeout"
    GMS_STATS_APPROXIMATEDISKSPACE = "/gms/stats/approximateDiskSpace"
    GMS_STATS_COLLECTION = "/gms/stats/collection"
    GMS_STATS_NONSTATSTABLE_RETENTION = "/gms/stats/nonStatsTable/retention"
    GMS_STATS_RETENTION = "/gms/stats/retention"
    GMS_STATS_STATSRETENTIONNOTIFICATION = "/gms/stats/statsRetentionNotification"
    GMS_STATSCOLLECTION_DEFAULT = "/gms/statsCollection/default"
    GMS_TOPOLOGYCONFIG = "/gms/topologyConfig"
    GMS_TOPOLOGYCONFIG_EXPORT = "/gms/topologyConfig/export"
    GMS_TOPOLOGYCONFIG_EXPORT_OVERLAY = "/gms/topologyConfig/export/overlay"
    GMS_TOPOLOGYCONFIG_EXPORT_PASSTHROUGH = "/gms/topologyConfig/export/passthrough"
    GMS_TOPOLOGYCONFIG_EXPORT_UNDERLAY = "/gms/topologyConfig/export/underlay"
    GMS_TOPOLOGYCONFIG_LINKINFO = "/gms/topologyConfig/linkInfo"
    GMS_TOPOLOGYCONFIG_MAP = "/gms/topologyConfig/map"
    GMS_TREECONFIG = "/gms/treeConfig"
    GMS_WIZARD = "/gms/wizard"
    GMSLICENSE = "/gmsLicense"
    GMSLICENSE_AAS_TOKEN_DISPLAY = "/gmsLicense/aas/token/display"
    GMSLICENSE_AAS_TOKEN_STATS = "/gmsLicense/aas/token/stats"
    GMSLICENSE_AAS_TOKEN_USAGE = "/gmsLicense/aas/token/usage"
    GMSLICENSE_AAS_TOKEN_VALIDATE = "/gmsLicense/aas/token/validate"
    GMSLICENSE_AAS_TOKEN_VALIDATE_HUB = "/gmsLicense/aas/token/validate/hub"
    GMSLICENSE_VALIDATION = "/gmsLicense/validation"
    GMSOPERATINGSYSTEM = "/gmsOperatingSystem"
    GMSOPERATINGSYSTEM_DISKSPACEFULL = "/gmsOperatingSystem/diskSpaceFull"
    GMSOPERATINGSYSTEM_ROOT_PASSWORDCHANGED = "/gmsOperatingSystem/root/passwordChanged"
    GMSREMOTEAUTH_JWT = "/gmsRemoteAuth/JWT"
    GMSREMOTEAUTH_OAUTH = "/gmsRemoteAuth/OAuth"
    GMSREMOTEAUTH_RADIUS = "/gmsRemoteAuth/RADIUS"
    GMSREMOTEAUTH_SAML = "/gmsRemoteAuth/SAML"
    GMSREMOTEAUTH_TACACS_PLUS = "/gmsRemoteAuth/TACACS+"
    GMSREMOTEAUTH_TYPE = "/gmsRemoteAuth/type"
    GMSSMTP = "/gmsSMTP"
    GMSSMTP_DELUNVERIFIEDEMAILS = "/gmsSMTP/delUnverifiedEmails"
    GMSSMTP_SENDVERIFICATIONEMAIL = "/gmsSMTP/sendVerificationEmail"
    GMSSMTP_TESTEMAIL = "/gmsSMTP/testEmail"
    GMSSMTP_UNVERIFIEDEMAILS = "/gmsSMTP/unverifiedEmails"
    GMSSMTP_VERIFYADDRESS = "/gmsSMTP/verifyAddress"
    GMSSERVER_HELLO = "/gmsserver/hello"
    GMSSERVER_PING = "/gmsserver/ping"
    HEALTH = "/health"
    HEALTH_ALARMPERIODSUMMARY = "/health/alarmPeriodSummary"
    HEALTH_HEALTHTHRESHOLDCONFIG = "/health/healthThresholdConfig"
    HEALTH_JITTERPERIODSUMMARY = "/health/jitterPeriodSummary"
    HEALTH_LATENCYPERIODSUMMARY = "/health/latencyPeriodSummary"
    HEALTH_LOSSPERIODSUMMARY = "/health/lossPeriodSummary"
    HEALTH_MOSPERIODSUMMARY = "/health/mosPeriodSummary"
    HOSTNAME = "/hostname"
    HTTPSCERTIFICATE = "/httpsCertificate"
    IDLE_CLEAR = "/idle/clear"
    IDLE_INCREMENT = "/idle/increment"
    IDPS = "/idps"
    IDS_AUTOSIGNATUREUPDATESTATE = "/ids/autoSignatureUpdateState"
    IDS_RESERVEDSIGNATURE = "/ids/reservedsignature"
    IDS_SIGNATURES = "/ids/signatures"
    IDS_SIGNATURES_SIGNATURE_FAMILY = "ids/signatures?signature_family=%s"
    IDS_SIGNATURES_DIFF = "/ids/signatures/diff"
    IKELESS = "/ikeless"
    IKELESS_SEEDSTATUS_APPLIANCE = "/ikeless/seedStatus/appliance"
    INBOUNDSHAPER = "/inboundShaper"
    INTERFACELABELS = "/interfaceLabels"
    INTERFACESTATE = "/interfaceState"
    IPALLOWLIST = "/ipAllowList"
    IPOBJECTS_ADDRESSGROUP = "/ipObjects/addressGroup"
    IPOBJECTS_ADDRESSGROUP_BULKUPLOAD = "/ipObjects/addressGroup/bulkUpload"
    IPOBJECTS_ADDRESSGROUP_MERGE = "/ipObjects/addressGroup/merge"
    IPOBJECTS_ADDRESSGROUPS = "/ipObjects/addressGroups"
    IPOBJECTS_SERVICEGROUP = "/ipObjects/serviceGroup"
    IPOBJECTS_SERVICEGROUP_BULKUPLOAD = "/ipObjects/serviceGroup/bulkUpload"
    IPOBJECTS_SERVICEGROUP_MERGE = "/ipObjects/serviceGroup/merge"
    IPOBJECTS_SERVICEGROUPS = "/ipObjects/serviceGroups"
    LICENSE_MANAGEMENTSETTINGS = "/license/managementSettings"
    LICENSE_NX = "/license/nx"
    LICENSE_PORTAL_APPLIANCE_ACCOUNT = "/license/portal/appliance/account"
    LICENSE_PORTAL_APPLIANCE_ACCOUNT_DISCOVERED = "/license/portal/appliance/account/discovered"
    LICENSE_PORTAL_APPLIANCE_EC_ACCOUNT_LICENSE = "/license/portal/appliance/ec/account/license"
    LICENSE_PORTAL_APPLIANCE2 = "/license/portal/appliance2"
    LICENSE_PORTAL_SUMMARY = "/license/portal/summary"
    LICENSE_PORTAL_SUMMARY_ACCOUNT = "/license/portal/summary/account"
    LINKAGGREGATION = "/linkAggregation"
    LINKINTEGRITYTEST = "/linkIntegrityTest"
    LIVETAILLOGGER_GETLOGGERS = "/liveTailLogger/getLoggers"
    LOCATION_ADDRESSTOLOCATION = "/location/addressToLocation"
    LOGINSESSIONS = "/loginSessions"
    LOOPBACK = "/loopback"
    LOOPBACKORCH_POOL = "/loopbackOrch/pool"
    LOOPBACKORCH_POOL_HISTORY = "/loopbackOrch/pool/history"
    LOOPBACKORCH_POOL_RECLAIM = "/loopbackOrch/pool/reclaim"
    LOOPBACKORCH_POOL_RECLAIMBYSEG = "/loopbackOrch/pool/reclaimBySeg"
    LOOPBACKORCH_POOL_RECLAIMBYSEGREGSUBNET = "/loopbackOrch/pool/reclaimBySegRegSubnet"
    MAPS_DELETEUPLOADEDMAP = "/maps/deleteUploadedMap"
    MAPS_GETUPLOADEDMAPS = "/maps/getUploadedMaps"
    MGMTSERVICES = "/mgmtServices"
    MODELSPEC = "/modelSpec"
    MODELSPEC_PORTLIST = "/modelSpec/portList"
    MULTICAST_CONFIG = "/multicast/config"
    MULTICAST_ENABLE = "/multicast/enable"
    MULTICAST_STATE_INTERFACES = "/multicast/state/interfaces"
    MULTICAST_STATE_NEIGHBORS = "/multicast/state/neighbors"
    MULTICAST_STATE_ROUTES = "/multicast/state/routes"
    NAC = "/nac"
    NAT_MAPS = "/nat/maps"
    NATALL = "/natAll"
    NATMAPS = "/natMaps"
    NATPOLICIES = "/natPolicies"
    NETFLOW = "/netFlow"
    NETWORKMEMORY = "/networkMemory"
    NETWORKROLEANDSITE = "/networkRoleAndSite"
    OPTIMIZATIONMAPS = "/optimizationMaps"
    ORCH_HA_INFO = "/orch-ha/info"
    ORCH_HA_INSTANCES = "/orch-ha/instances"
    ORCH_HA_NOTIFICATIONCONFIG = "/orch-ha/notificationConfig"
    ORCH_HA_PRIMARY = "/orch-ha/primary"
    ORCH_HA_PRIMARY_STATUS = "/orch-ha/primary/status"
    ORCH_HA_REACHABILITY = "/orch-ha/reachability"
    OSPF_CONFIG_ALLVRFS_INTERFACES = "/ospf/config/allVrfs/interfaces"
    OSPF_CONFIG_ALLVRFS_SYSTEM = "/ospf/config/allVrfs/system"
    OSPF_CONFIG_AREAS = "/ospf/config/areas"
    OSPF_CONFIG_INTERFACES = "/ospf/config/interfaces"
    OSPF_CONFIG_SYSTEM = "/ospf/config/system"
    OSPF_STATE_ALLVRFS_INTERFACES = "/ospf/state/allVrfs/interfaces"
    OSPF_STATE_ALLVRFS_NEIGHBORS = "/ospf/state/allVrfs/neighbors"
    OSPF_STATE_ALLVRFS_SYSTEM = "/ospf/state/allVrfs/system"
    OSPF_STATE_INTERFACES = "/ospf/state/interfaces"
    OSPF_STATE_NEIGHBORS = "/ospf/state/neighbors"
    OSPF_STATE_SYSTEM = "/ospf/state/system"
    OVERLAYMANAGERPROPERTIES_DEFAULT = "/overlayManagerProperties/default"
    PORTFORWARDING = "/portForwarding"
    PORTPROFILES = "/portProfiles"
    PORTPROFILES_ISLABELINUSE = "/portProfiles/isLabelInUse"
    QOSPOLICIES = "/qosMaps"
    RBAC_ALLOWEDRESTAPIS = "/rbac/allowedRestApis"
    RBAC_LEGACYAPI = "/rbac/legacyApi"
    RBAC_ROLE_MENUASSIGNED = "/rbac/role/menuAssigned"
    REACHABILITY = "/reachability"
    REACHABILITY_GMS = "/reachability/gms"
    REACHABILITY_GMS2 = "/reachability/gms2"
    REACHABILITY_GMS2_APPLIANCESREACHABILITY = "/reachability/gms2/appliancesReachability"
    REGIONS_APPLIANCES_REGIONID = "/regions/appliances/regionId"
    RELEASE = "/release"
    RELEASE_NOTIFICATIONS = "/release/notifications"
    RELEASE_NOTIFICATIONS_DELAY = "/release/notifications/delay"
    RELEASE_NOTIFICATIONS_DISMISS = "/release/notifications/dismiss"
    REMOTELOGRECEIVER = "/remoteLogReceiver"
    REMOTELOGRECEIVER_SEQUENCEID_LATEST = "/remoteLogReceiver/sequenceId/latest"
    REMOTELOGRECEIVER_SUBSCRIBE = "/remoteLogReceiver/subscribe"
    REMOTELOGRECEIVER_WEBSOCKET_STATUS = "/remoteLogReceiver/websocket/status"
    REPORTS = "/reports"
    RESOLVER = "/resolver"
    RESTAPICONFIG = "/restApiConfig"
    RESTREQUESTTIMESTATS = "/restRequestTimeStats"
    RESTREQUESTTIMESTATS_SUMMARY = "/restRequestTimeStats/summary"
    RMAWIZARD = "/rmaWizard"
    RMAWIZARD_CHECKINTERFACEMAPPING = "/rmaWizard/checkInterfaceMapping"
    ROUTELABELS = "/routeLabels"
    ROUTEMAPS = "/routeMaps"
    SAAS_OPTIMIZATION = "/saas/optimization"
    SDWANAI_CHAT_LOGS = "/sdwanai/chat/logs"
    SDWANAI_CONTEXT_CLEAR = "/sdwanai/context/clear"
    SDWANAI_ENABLESASECOPILOT = "/sdwanai/enableSaseCopilot"
    SDWANAI_FEEDBACK = "/sdwanai/feedback"
    SDWANAI_SEARCH = "/sdwanai/search"
    SDWANAI_STOP = "/sdwanai/stop"
    SECUREWEBSERVICESCONFIG = "/secureWebServicesConfig"
    SECUREWEBSERVICESCONFIG_URLLOOKUP = "/secureWebServicesConfig/urlLookUp"
    SECURITY_CIPHERPROFILE = "/security/cipherProfile"
    SECURITY_CIPHERPROFILE_ACTIVATE = "/security/cipherProfile/activate"
    SECURITY_CIPHERPROFILE_ACTIVEPROFILE = "/security/cipherProfile/activeProfile"
    SECURITY_CIPHERPROFILE_CLONE = "/security/cipherProfile/clone"
    SECURITY_CIPHERPROFILE_DEFAULTCIPHERPARAMETERS = "/security/cipherProfile/defaultCipherParameters"
    SECURITY_CIPHERPROFILE_VALIDATE = "/security/cipherProfile/validate"
    SECURITY_CIPHERPROFILE_VALIDATE_GMS = "/security/cipherProfile/validate/gms"
    SECURITY_DDOS_PROTECTIONPROFILES_APPLIANCE = "/security/ddos/protectionProfiles/appliance"
    SECURITY_ENDENTITYCERTIFICATES = "/security/endEntityCertificates"
    SECURITYMAPS = "/securityMaps"
    SESSION = "/session"
    SESSION_ACTIVESESSIONS_DELETE = "/session/activeSessions/delete"
    SHAPER = "/shaper"
    SHELL_SHELLACCESSSETTING = "/shell/shellAccessSetting"
    SNATMAPS = "/snatMaps"
    SPPORTAL_ACCOUNT_KEY_CHANGECOUNT = "/spPortal/account/key/changeCount"
    SPPORTAL_ACCOUNT_KEY_CHANGESTATUS = "/spPortal/account/key/changeStatus"
    SPPORTAL_ACCOUNT_KEY_GENERATE = "/spPortal/account/key/generate"
    SPPORTAL_ACCOUNT_LICENSE_APPLIANCE_ECSP_ASSIGN = "/spPortal/account/license/appliance/ecsp/assign"
    SPPORTAL_ACCOUNT_LICENSE_APPLIANCE_ECSP_STATUS = "/spPortal/account/license/appliance/ecsp/status"
    SPPORTAL_ACCOUNT_LICENSE_APPLIANCE_ECSP_UNASSIGN = "/spPortal/account/license/appliance/ecsp/unassign"
    SPPORTAL_ACCOUNT_LICENSE_FEATURE = "/spPortal/account/license/feature"
    SPPORTAL_ACCOUNT_LICENSE_TYPE = "/spPortal/account/license/type"
    SPPORTAL_ACCOUNT_OLDKEY = "/spPortal/account/oldKey"
    SPPORTAL_ACCOUNT_SECONDARY = "/spPortal/account/secondary"
    SPPORTAL_APPEXPRESSAPPCONFIG = "/spPortal/appExpressAppConfig"
    SPPORTAL_APPEXPRESSGROUP_CONFIG = "/spPortal/appExpressGroup/config"
    SPPORTAL_APPLIANCEWSSTATUS = "/spPortal/applianceWSStatus"
    SPPORTAL_APPLICATIONTAGS_INFO = "/spPortal/applicationTags/info"
    SPPORTAL_BROADCASTMESSAGE = "/spPortal/broadcastMessage"
    SPPORTAL_CONNECTIVITY_APPLIANCE = "/spPortal/connectivity/appliance"
    SPPORTAL_CONNECTIVITY_ORCHESTRATOR = "/spPortal/connectivity/orchestrator"
    SPPORTAL_CREATECASEWITHPORTAL = "/spPortal/createCaseWithPortal"
    SPPORTAL_DNSCLASSIFICATION = "/spPortal/dnsClassification"
    SPPORTAL_DNSCLASSIFICATION_INFO = "/spPortal/dnsClassification/info"
    SPPORTAL_INTERNETDB_GEOLOCATEIP = "/spPortal/internetDb/geoLocateIp"
    SPPORTAL_INTERNETDB_IPINTELLIGENCE = "/spPortal/internetDb/ipIntelligence"
    SPPORTAL_INTERNETDB_IPINTELLIGENCE_INFO = "/spPortal/internetDb/ipIntelligence/info"
    SPPORTAL_INTERNETDB_IPINTELLIGENCE_SEARCH = "/spPortal/internetDb/ipIntelligence/search"
    SPPORTAL_INTERNETDB_IPINTELLIGENCE_TOTAL = "/spPortal/internetDb/ipIntelligence/total"
    SPPORTAL_INTERNETDB_SERVICEIDTOSAASID = "/spPortal/internetDb/serviceIdToSaasId"
    SPPORTAL_INTERNETDB_SERVICEIDTOSAASID_COUNT = "/spPortal/internetDb/serviceIdToSaasId/count"
    SPPORTAL_INTERNETDB_SERVICEIDTOSAASID_COUNTRIES = "/spPortal/internetDb/serviceIdToSaasId/countries"
    SPPORTAL_INTERNETDB_SERVICEIDTOSAASID_SAASAPPS = "/spPortal/internetDb/serviceIdToSaasId/saasApps"
    SPPORTAL_IPPROTOCOLNUMBERS = "/spPortal/ipProtocolNumbers"
    SPPORTAL_METERFLOWCLASSIFICATION = "/spPortal/meterFlowClassification"
    SPPORTAL_METERFLOWCLASSIFICATION_INFO = "/spPortal/meterFlowClassification/info"
    SPPORTAL_PORTPROTOCOLCLASSIFICATION_INFO = "/spPortal/portProtocolClassification/info"
    SPPORTAL_REGISTRATION_ACCOUNT = "/spPortal/registration/account"
    SPPORTAL_SAASCLASSIFICATION = "/spPortal/saasClassification"
    SPPORTAL_SAASCLASSIFICATION_INFO = "/spPortal/saasClassification/info"
    SPPORTAL_TCPUDPPORTS = "/spPortal/tcpUdpPorts"
    SPPORTAL_TOPSITES = "/spPortal/topSites"
    SPPORTAL_TRAFFICBEHAVIOR = "/spPortal/trafficBehavior"
    SPPORTAL_TRAFFICBEHAVIOR_INFO = "/spPortal/trafficBehavior/info"
    SPPORTAL_ZTP = "/spPortal/ztp"
    SSL = "/ssl"
    SSLCACERTIFICATE = "/sslCACertificate"
    SSLCACERTIFICATE_GETTEXT = "/sslCACertificate/getText"
    SSLCACERTIFICATE_VALIDATION = "/sslCACertificate/validation"
    SSLCERTIFICATE_GETINFO = "/sslCertificate/getInfo"
    SSLCERTIFICATE_GETTEXT = "/sslCertificate/getText"
    SSLSUBSTITUTECERTIFICATE = "/sslSubstituteCertificate"
    SSLSUBSTITUTECERTIFICATE_VALIDATION = "/sslSubstituteCertificate/validation"
    STATS_AGGREGATE_APPLICATION2 = "/stats/aggregate/application2"
    STATS_AGGREGATE_AVAILABILITY_APPLIANCE = "/stats/aggregate/availability/appliance"
    STATS_AGGREGATE_AVAILABILITY_INTERFACE = "/stats/aggregate/availability/interface"
    STATS_AGGREGATE_AVAILABILITY_NETWORKROLE = "/stats/aggregate/availability/networkRole"
    STATS_AGGREGATE_AVAILABILITY_TUNNEL = "/stats/aggregate/availability/tunnel"
    STATS_AGGREGATE_AVAILABILITY_TUNNEL_SERVICE = "/stats/aggregate/availability/tunnel/service"
    STATS_AGGREGATE_BOOST = "/stats/aggregate/boost"
    STATS_AGGREGATE_DNS = "/stats/aggregate/dns"
    STATS_AGGREGATE_DSCP = "/stats/aggregate/dscp"
    STATS_AGGREGATE_FLOW = "/stats/aggregate/flow"
    STATS_AGGREGATE_FLOW_ACTIVE = "/stats/aggregate/flow/active"
    STATS_AGGREGATE_INTERFACE = "/stats/aggregate/interface"
    STATS_AGGREGATE_INTERFACEOVERLAY = "/stats/aggregate/interfaceOverlay"
    STATS_AGGREGATE_JITTER = "/stats/aggregate/jitter"
    STATS_AGGREGATE_MOS = "/stats/aggregate/mos"
    STATS_AGGREGATE_PORTS = "/stats/aggregate/ports"
    STATS_AGGREGATE_SECURITYPOLICY = "/stats/aggregate/securityPolicy"
    STATS_AGGREGATE_TOPTALKERS_DESTINATIONS = "/stats/aggregate/topTalkers/destinations"
    STATS_AGGREGATE_TOPTALKERS_SPLIT = "/stats/aggregate/topTalkers/split"
    STATS_AGGREGATE_TRAFFICBEHAVIOR = "/stats/aggregate/trafficBehavior"
    STATS_AGGREGATE_TRAFFICCLASS = "/stats/aggregate/trafficClass"
    STATS_AGGREGATE_TUNNEL = "/stats/aggregate/tunnel"
    STATS_AGGREGATE_USER2 = "/stats/aggregate/user2"
    STATS_TIMESERIES_CPUSTAT = "/stats/timeseries/cpustat"
    STATS2_AGGREGATE_APDEX = "/stats2/aggregate/apdex"
    STATS2_AGGREGATE_APPLICATION = "/stats2/aggregate/application"
    STATS2_AGGREGATE_APPLICATION2 = "/stats2/aggregate/application2"
    STATS2_AGGREGATE_APPLICATIONPERFORMANCE = "/stats2/aggregate/applicationPerformance"
    STATS2_AGGREGATE_DNS = "/stats2/aggregate/dns"
    STATS2_AGGREGATE_INTERFACEOVERLAY = "/stats2/aggregate/interfaceOverlay"
    STATS2_AGGREGATE_IPSLA = "/stats2/aggregate/ipsla"
    STATS2_AGGREGATE_MOS = "/stats2/aggregate/mos"
    STATS2_AGGREGATE_OVERLAYS_BANDWIDTH = "/stats2/aggregate/overlays/bandwidth"
    STATS2_AGGREGATE_PORTS = "/stats2/aggregate/ports"
    STATS2_AGGREGATE_SHAPER = "/stats2/aggregate/shaper"
    STATS2_AGGREGATE_TOPTALKERS = "/stats2/aggregate/topTalkers"
    STATS2_AGGREGATE_TUNNEL = "/stats2/aggregate/tunnel"
    STATS2_AGGREGATE_USER2 = "/stats2/aggregate/user2"
    STATS3_AGGREGATE_APPLIANCE = "/stats3/aggregate/appliance"
    STATS3_AGGREGATE_INTERFACE = "/stats3/aggregate/interface"
    STATS3_AGGREGATE_TUNNEL = "/stats3/aggregate/tunnel"
    STATSCOLLECTOR = "/statsCollector"
    SUBNETS = "/subnets"
    SUBNETS_ALL = "/subnets/all"
    SUBNETS_FORDISCOVERED = "/subnets/forDiscovered"
    SYNCSTATE = "/syncState"
    TCA = "/tca"
    TCPDUMP = "/tcpdump"
    TCPDUMP_RUN = "/tcpdump/run"
    TCPDUMP_TCPDUMPSTATUS = "/tcpdump/tcpdumpStatus"
    TEMPLATE = "/template"
    TEMPLATE_APPLIANCEASSOCIATION2 = "/template/applianceAssociation2"
    TEMPLATE_DELETETEMPLATEGROUP = "/template/deleteTemplateGroup"
    TEMPLATE_HISTORY = "/template/history"
    TEMPLATE_HISTORY_GROUPLIST = "/template/history/groupList"
    TEMPLATE_TEMPLATEGROUPSPRIORITIES = "/template/templateGroupsPriorities"
    THIRDPARTYLICENSES = "/thirdPartyLicenses"
    THIRDPARTYSERVICES = "/thirdPartyServices"
    THIRDPARTYTUNNELS = "/thirdPartyTunnels"
    TRAFFICBEHAVIORMODE = "/trafficBehaviorMode"
    TUNNELS = "/tunnels"
    TUNNELS_BONDED_CONFIG_GETBATCH = "/tunnels/bonded/config/getBatch"
    TUNNELS_BONDED_STATE = "/tunnels/bonded/state"
    TUNNELS_BONDED_STATE_GETBATCH = "/tunnels/bonded/state/getBatch"
    TUNNELS_PHYSICAL_STATE_GETBATCH = "/tunnels/physical/state/getBatch"
    TUNNELS_PHYSICAL_TRACEROUTE = "/tunnels/physical/traceroute"
    TUNNELS_PHYSICAL_TRACEROUTESTATE = "/tunnels/physical/tracerouteState"
    TUNNELS_THIRDPARTY_STATE = "/tunnels/thirdParty/state"
    TUNNELS2 = "/tunnels2"
    TUNNELS2_BONDED = "tunnels2/bonded"
    TUNNELS2_BONDEDTUNNELSWITHPHYSICALTUNNEL = "/tunnels2/bondedTunnelsWithPhysicalTunnel"
    TUNNELS2_TUNNELCOUNTS = "/tunnels2/tunnelCounts"
    TUNNELSCONFIGURATION_DEPLOYMENT = "/tunnelsConfiguration/deployment"
    UIUSAGESTATS = "/uiUsageStats"
    USERACCOUNT = "/userAccount"
    USERACCOUNT_PASSWORDSETTINGS = "/userAccount/passwordSettings"
    USERS = "/users"
    USERS_FORGOTPASSWORD = "/users/forgotPassword"
    USERS_NEWTFAKEY = "/users/newTfaKey"
    USERS_NOTIFYPASSWORDEXPIRY = "/users/notifyPasswordExpiry"
    USERS_PASSWORD = "/users/password"
    USERS_RESETPASSWORD = "/users/resetPassword"
    USERS_VALIDATECOMMONWORDS = "/users/validateCommonwords"
    VALIDATEAPPLIANCEUPGRADE = "/validateApplianceUpgrade"
    VIRTUALIF_LOOPBACK = "/virtualif/loopback"
    VRF_CONFIG = "/vrf/config"
    VRF_CONFIG_MAPS = "/vrf/config/maps"
    VRF_CONFIG_SECURITYPOLICIESSEGMENTS = "/vrf/config/securityPoliciesSegments"
    VRF_CONFIG_SNATMAPS = "/vrf/config/snatMaps"
    VRFSEGMENTS = "/vrfSegments"
    VRRP = "/vrrp"
    VTI = "/virtualif/vti"
    VXLAN_CONFIG = "/vxlan/config"
    VXLAN_SEGVNIMAP = "/vxlan/segVniMap"
    VXLAN_STATE = "/vxlan/state"
    VXOAIMAGES = "/vxoaImages"
    VXOAHOSTNAME = "/vxoaHostname"
    WCCP_CONFIG_GROUP = "/wccp/config/group"
    WCCP_CONFIG_SYSTEM = "/wccp/config/system"
    WCCP_STATE = "/wccp/state"

    GET_UNDERLAY_TUNNELS = "appliance/rest?nePk=%s&url=getMultipleTunnels"
    SET_UNDERLAY_TUNNELS = "appliance/rest?nePk=%s&url=addMultipleTunnels"
    DEL_UNDERLAY_TUNNELS = "appliance/rest?nePk=%s&url=deleteMultipleTunnels"
    STA_UNDERLAY_TUNNELS = "appliance/rest?nePk=%s&url=getStateMultipleTunnels"
    MGMT_SERVICES="appliance/rest?nePk=%s&url=mgmtServices"
    APPLIANCE_REST_INTERFACELABELS="appliance/rest?nePk=%s&url=interfaceLabels"
    APPLIANCE_NETWORK_INTERFACES="appliance/rest?nePk=%s&url=networkInterfaces"
    APPLICATION_DEFINATION = "applicationDefinition/saasClassification?id=%s"
    APPLICATION_DEFINATION_UDA = "applicationDefinition?base=saasClassification&resourceKey=userDefined"
    PASSTHROUGH_TUNNELS = "tunnels2/passThrough?limit=%s&matchingAlias=%s&&&&&&&&&&&&&&&"
    DSCP_OVERRIDE = "appliance/rest?nePk=%s&url=qosMaps/dscpOverride"
    LINK_AGGREGATION = "linkAggregation/%s"
    IDS_STATE = "ids/state"
    IDS_CONFIG = "ids/config"
    IDS_ALL_RULES = "ids/signatures/0/rules/search?filter=&onlywhitelisted=false"
    IDS_IPS_RULES = "ids/signatures/rules?profile=%s&filter=%s&signatureAction=%s&classtype=%s&severity=%s&affected_products=%s&rule_category=%s"
    IDS_SIGNATURES_PROFILES = "ids/signatures/profiles"
    IDS_PROFILE_STATE = "ids/profilestate"
    IDS_EVENTS = "appliance/rest?nePk=%s&url=idsips/events"
    IDS_IPS_STATS = "appliance/rest?nePk=%s&url=idsips/stats"
    IDS_IPS_UPDATE_SIGNATURES = "ids/updateSignatureFromPortal"
    SECURITY_MAPS = "appliance/rest?nePk=%s&url=securityMaps"
    SECURITY_MAPS_DELETE = "appliance/rest?nePk=%s&url=securityMaps/%s"
    SECURITY_MAP_SETTINGS = "appliance/rest?nePk=%s&url=securityMapsSettings"
    LINKINTIGRITYTEST_RUN = "linkIntegrityTest/run"
    LINKINTIGRITYTEST_STATUS = "linkIntegrityTest/status?nePk=%s"
    GET_TUNNELS = "tunnels2/getTunnelsBetweenAppliances?limit=%s&&&"
    ADDRESS_GROUP = "ipObjects/addressGroup"
    ADDRESS_GROUP_NAME = "ipObjects/addressGroup?name=%s"
    ADDRESS_GROUP_DELETE = "ipObjects/addressGroup?name=%s"
    GMS_ADDRESS_GROUP_GET = "ipObjects/addressGroup"
    GMS_ADDRESS_GROUP_POST = "ipObjects/addressGroup"
    GMS_ADDRESS_GROUP_DELETE = "ipObjects/addressGroup?name=%s"
    GMS_ADDRESS_GROUP_MEMORY_CONSUMED_GET = "ipObjects/memoryConsumed?type=addressGroups"
    GMS_BULK_ADDRESS_GROUP_POST = "ipObjects/addressGroups"
    GMS_SERVICE_GROUP_GET = "ipObjects/serviceGroup"
    GMS_SERVICE_GROUP_POST = "ipObjects/serviceGroup"
    GMS_SERVICE_GROUP_DELETE = "ipObjects/serviceGroup?name=%s"
    GMS_BULK_SERVICE_GROUP_POST = "ipObjects/serviceGroups"
    GMS_ACL_GET = "acls?nePk=%s"
    GMS_ACL_POST = "appliance/rest?nePk=%s&url=acls"
    GMS_ROUTE_POLICY_GET = "routeMaps?nePk=%s"
    GMS_ROUTE_POLICY_POST = "appliance/rest?nePk=%s&url=routeMaps"
    GMS_QOS_POLICY_GET = "qosMaps?nePk=%s"
    GMS_QOS_POLICY_POST = "appliance/rest?nePk=%s&url=qosMaps"
    GMS_PHYSICAL_TUNNEL = "tunnels2/physical?limit=10&&&&&&&&&&&&&&"
    GMS_TUNNEL_UNDERLAY_STATUS = "tunnels2/physical/%s?limit=1&&"
    GMS_TUNNEL_UNDERLAY_STATUS_POST = "tunnels/physical/state?state="
    GMS_TUNNEL_UNDERLAY_TUNNELS_IDS = "tunnels/physical/tunnelIds?state=&nePk=%s"
    GMS_TUNNEL_UNDERLAY_TUNNELS_CONFIG = "tunnels/physical/config/getBatch?nePk=%s"
    GMS_TUNNEL_PT_TUNNELS_IDS = "tunnels/physical/tunnelIds?state=&nePk=%s"
    GMS_TUNNEL_PT_TUNNELS_CONFIG = "tunnels/passThrough/config/getBatch?nePk=%s"
    GMS_TUNNEL_PT_TUNNELS_STATE = "tunnels/passThrough/state/getBatch?nePk=%s"
    GMS_TUNNEL_PASSTHROUGH_TUNNELS_IDS = "tunnels/passThrough/tunnelIds?state=&nePk=%s&_=%s"
    APPLIANCE_REST_NEPK_SYSTEM = "appliance/rest?nePk=%s&url=system"
    MULTICAST_CONFIG = "multicast/config/%s?cached=true"
    MULTICAST_ENABLE = "multicast/enable/%s?cached=true"
    GMS_VRRP_NEPK = "vrrp?nePk=%s&cached=%s"
    APPLIANCE_REST_NEPK_VRRP = "appliance/rest?nePk=%s&url=vrrp"
    OVERLAYS_CONFIG_REGIONS = "gms/overlays/config/regions"
    OVERLAYS_CONFIG = "gms/overlays/config/"
    OVERLAYS_CONFIG_WITH_ID = "gms/overlays/config?overlayId=%s"
    NETFLOW_APPLIANCE = "netFlow?nePk=%s&cached=true"
    SESSION_AFFINITY_TIMEOUT = "sessionAffinityConfig"
    UISETTINGS = "uiSettings"
    PROGRESSALL = "orchestration/progress/all"
    AUDITLOG = "action?startTime=%s&endTime=%s&limit=500&logLevel=0&&"
    AUDITLOG1 = "action?startTime=%s&endTime=%s&limit=1000&logLevel=0&&"
    IKELESSCONFIG = "ikeless/config"
    IKELESSHISTORY = "ikeless/seedHistory"
    IKELESSSEEDSTATUS = "ikeless/seedStatus"
    SCHEDULEDJOBS2 = "gms/job?jobCategory=%s&"
    GMS_JOB_CATEGORY = "gms/job?currentlyRunningJob=true&jobCategory=%s&"
    VRF = "vrf/config"
    VRF_ENABLE = "vrf/config/enable"
    VRF_SEGMENTS = "vrf/config/segments"
    VRF_DNAT = "vrf/config/maps?srcSegmentId=%s"
    VRF_SNAT = "vrf/config/snatMaps"
    VRF_ZONES_MAP = "zones/vrfZonesMap"
    VRF_SECURITY_POLICY_MAP = "vrf/config/securityPolicies?map=%s"
    GMS_SECURITY_SETTINGS = "security/advancedSettings"
    BGP_CONFIG_VRF = "vxoaChannel/%s/rest/json/bgp/config/vrfs/%s/system"
    VRF_SEGMENTS_ID = "vrf/config/segments?id=%s"
    VRF_ZONES = "zones?allVRFZones=true"
    VRF_SEGMENTS_Overlays = "vrf/config/segOverlay?_"
    VRF_Overlay_seg = "vrf/config/segOverlay"
    SHELL_ACCESS_SETTING = "appliance/rest?nePk=%s&url=shell/shellAccessSetting"
    TCPDUMP_STATUS = "tcpdump/status?nePk=%s"
    BUILT_IN_POLICY = "saMap?nePk=%s"
    APPLIANCE_LINK_BONDING = "appliance/rest?nePk=%s&url=virtualif/linkBonding/config"
    STATS_COLLECTOR_ENABLE_ADVANCE = "statsCollector/enableAdvanceStatsCollection"
    STATS_COLLECTOR_DISABLE_LEGACY = "statsCollector/disableLegacyStatsCollection"
    STATS_COLLECTOR_CONFIG = "statsCollector/config"
    STATS_COLLECTOR_STATUS = "statsCollector/status"
    STATS_COLLECTOR_MIGRATION_STATUS = "statsCollector/migrationStatus"
    STATS_COLLECTOR_UNSUPPORTED_APPLIANCES = "statsCollector/unsupportedAppliances"
    STATS_COLLECTOR_MAX_APPLIANCES = "statsCollector/maxAppliances"
    STATS_COLLECTOR_REACHABLE_DEP_ID = "statsCollector/reachable/%s"    #deploymentID
    STATS_COLLECTOR_SIGNING_KEY_PUBLIC = "statsCollector/signingKey/public"
    LOGGING = "logging?nePk=%s"
    VRF_SEGMENT_ZONES_MAP = "zones/vrfSegmentZonesMap"
    PROTECTION_PROFILE = "appliance/rest?nePk=%s&url=security/ddos/protectionProfile"
    ScheduledJobs2 = "gms/job?id=%s"
    BGP_CONFIG_GLOBAL = "bgp/config/system/global"
    OSPF_CONFIG_VRF = "vxoaChannel/%s/rest/json/ospf/config/vrfs/%s/system"
    DNS_PROXY_CONFIG="dnsProxy/config?nePk=%s&cached=false"
    APPLIANCE_END_ENTITY = "appliance/security/endEntityCertificates?nePk=%s"
    DELETE_APPLIANCE_END_ENTITY = "appliance/security/endEntityCertificates?nePk=%s&label=%s"
    UPLOAD_END_ENTITY = "appliance/security/endEntityCertificates/upload?nePk=%s&label=%s&qqfile=%s"
    ADD_CUSTOM_CA_CERT_STORE = "customCert"
    DEL_CUSTOM_CA_CERT_STORE = "customCert?id=%s"
    GMS_END_ENTITY = "security/endEntityCertificates"
    DELETE_GMS_END_ENTITY = "security/endEntityCertificates?label=%s"
    UPLOAD_GMS_END_ENTITY = "security/endEntityCertificates/upload?label=%s&qqfile=%s"
    GMS_HTTPS_CERT = "gms/httpsCertificate/endEntityCertificate?label=%s"
    CUSTOM_TRUST_ENABLE = "customCert/enable"
    DEFAULT_CA_CERTS = "customCert/caCertsFromDefaultTrustStore"
    ROLES = "roles"
    ROLES_NEXTID = "roles/nextId"
    ADD_EST_SERVER = "security/estServer"
    DELETE_EST_SERVER = "security/estServer?name=%s"
    ADD_END_ENTITY_PROFILE = "security/endEntityProfiles"
    DELETE_END_ENTITY_PROFILE = "security/endEntityProfiles?label=%s"
    GET_APPLIANCE_END_ENTITY = "appliance/security/endEntityCertificates?nePk=%s&cached=false"
    THIRDPARTYSERVICES_NETSKOPE_CONNECTIVITY = "thirdPartyServices/netskope/connectivity"
    THIRDPARTYSERVICES_NETSKOPE_SUBSCRIPTION = "thirdPartyServices/netskope/subscription"
    THIRDPARTYSERVICES_NETSKOPE_PAUSEORCHESTRATION = "thirdPartyServices/netskope/pauseOrchestration"
    THIRDPARTYSERVICES_NETSKOPE_POLLINGINTERVAL = "thirdPartyServices/netskope/pollingInterval"
    THIRDPARTYSERVICES_NETSKOPE_INTERFACES = "thirdPartyServices/netskope/interfaces"
    THIRDPARTYSERVICES_NETSKOPE_ASSOCIATION = "thirdPartyServices/netskope/applianceAssociation"
    THIRDPARTYSERVICES_NETSKOPE_INTERFACE_TUNNELSETTING = "thirdPartyServices/netskope/interfaceTunnelSetting"
    THIRDPARTYSERVICES_NETSKOPE_IPSLARULE = "thirdPartyServices/netskope/ipslaRuleDestination"
    THIRDPARTYSERVICES_NETSKOPE_IPSLASETTING = "thirdPartyServices/netskope/ipslaSetting"
    APP_EXPRESS_GROUP_CONFIG = "applicationDefinition/appExpressGroup/config"
    APP_EXPRESS_DELETE_GROUP = "applicationDefinition/appExpressGroup/config?groupName=%s"
    APP_EXPRESS_GROUP_ASSOCIATION = "applicationDefinition/appExpressGroup/association"
    APP_EXPRESS_GROUP_STATE = "appliance/rest?nePk=%s&url=/appExpressGroup/state"
    ROUTE_LABELS = "routeLabels"
    ROUTE_LABELS_NEXTID = "routeLabels/nextId"
    ROUTE_LABELS_VERSIONCOUNTER = "routeLabels/versionCounter"
    ROUTE_LABELS_STATUS = "routeLabels/state?nePk=%s"
    BRIDGE_GROUP = "bridgeGroups?nePk=%s&cached=false"
    VRF_SEGMENT_ZONES_MAPS="zones/vrfSegmentZonesMap"
    VRF_ZONE = "zones?allVRFZones=false"
    BUILT_IN_POLICIES = "saMap?nePk=%s"


def _get_appliance_info(host_mgmt_addr, nepk):
    """
    Helper function to get appliance information from Orchestrator.
    Returns tuple: (appliance_name, appliance_ip)
    """
    if not nepk:
        return None, None

    try:
        appliance_cookie = createGmsRestSession()
        appliance_url = f"https://{host_mgmt_addr}/gms/rest/appliance?nePk={nepk}"
        appliance_req = urllib.request.Request(appliance_url, headers={'Cookie': appliance_cookie})
        if 'orchCsrfToken' in appliance_cookie:
            x_xsrf = re.findall(r'orchCsrfToken=(.*?);', appliance_cookie)[0]
            appliance_req.add_header('X-XSRF-Token', x_xsrf)
        appliance_resp = urllib.request.urlopen(appliance_req, timeout=5)
        appliance_data = json.loads(appliance_resp.read().decode())
        appliance_name = appliance_data.get('hostName', nepk)
        appliance_ip = appliance_data.get('IP', None)
        closeGmsRestSession(appliance_cookie)
        return appliance_name, appliance_ip
    except Exception as e:
        logger.debug(f"Failed to get appliance info for nePk={nepk}: {e}")
        return None, None


def _build_gms_target_info(host_mgmt_addr, tail_url, data=None):
    """
    Helper function to build target information for GMS REST API errors.
    Extracts nePk from URL or data and returns formatted target string.
    """
    # Extract nePk from URL or data
    nepk = None
    if 'nePk=' in tail_url:
        nepk_match = re.search(r'nePk=([^&]+)', tail_url)
        if nepk_match:
            nepk = nepk_match.group(1)
    elif isinstance(data, dict) and 'nePk' in data:
        nepk = data.get('nePk')
    
    # Get appliance information if nePk is present
    appliance_name, appliance_ip = _get_appliance_info(host_mgmt_addr, nepk)
    
    # Build target information
    if appliance_name and appliance_ip:
        return f"Orchestrator REST API targeting appliance '{appliance_name}' (Appliance IP: {appliance_ip}, Orchestrator: {host_mgmt_addr})"
    elif appliance_name:
        return f"Orchestrator REST API targeting appliance '{appliance_name}' (Orchestrator: {host_mgmt_addr})"
    else:
        return f"Orchestrator (Orchestrator: {host_mgmt_addr})"


    # CLOUD SERVICES
    AZURE_ACCT = "cloudDeployment/azure/accounts"
    AZURE_DEL_ACCT = "cloudDeployment/azure/accounts?id=%s"
    AZURE_GET_ACCT = "cloudDeployment/azure/accounts"

    AZURE_DEP_ROUTESERVER = "cloudDeployment/azure/route-server"
    AZURE_DEP_ROUTESERVER_STATUS = "cloudDeployment/azure/route-server/deploy-status?id=%s"
    AZURE_GET_ROUTESERVER = "cloudDeployment/azure/route-server"
    AZURE_TERMINATE_ROUTESERVER = "cloudDeployment/azure/route-server?id=%s"

    AZURE_DEPLOY_LOADBALANCER = "cloudDeployment/azure/load-balancer"
    AZURE_GET_LOADBALANCER = "cloudDeployment/azure/load-balancer"
    AZURE_TERMINATE_LOADBALANCER = "cloudDeployment/azure/load-balancer?id=%s"
    AZURE_DEP_LOADBALANCER_STATUS = "cloudDeployment/azure/load-balancer/deploy-status?id=%s"

    AZURE_GET_VHUB_NVA="cloudDeployment/azure-nva/edgeconnects"
    AZURE_DEPLOY_VHUB_NVA="cloudDeployment/azure-nva/edgeconnects"
    AZURE_TERMINATE_VHUB_NVA="cloudDeployment/azure-nva/edgeconnects?id=%s"
    AZURE_GET_VHUB_NVA_STATUS="cloudDeployment/azure-nva/edgeconnects/deploy-status?id=%s"

    AZURE_DEPLOY_VEDGE_CONNECT = "cloudDeployment/azure/edgeconnects"
    AZURE_GET_VEDGE_CONNECT = "cloudDeployment/azure/edgeconnects"
    AZURE_TERMINATE_VEDGE_CONNECT = "cloudDeployment/azure/edgeconnects?id=%s"
    AZURE_DEP_VEDGE_CONNECT_STATUS = "cloudDeployment/azure/edgeconnects/deploy-status?id=%s"

    AZURE_NM_SUBSCRIPTION = "thirdPartyServices/azure/lan-side-connectivity/lanSideSubscription"
    AZURE_NM_UPDATE_LANINTERFACES = "thirdPartyServices/azure/lanInterfaces"
    AZURE_NM_UPDATE_BGP_ASN_POOL = "gms/bgp/asn/range"
    AZURE_NM_CREATE_RESOURCE_RULE = "thirdPartyServices/azure/lan-side-connectivity/azureConfiguration"
    AZURE_NM_ASSOCIATE="thirdPartyServices/azure/lan-side-connectivity/applianceAssociation"
    GET_ALL_SUBNETS_NEPK ="subnets/all?nePk=%s"

def createGmsRestSession():
    host = GmsTestGlobals.getGMSHost()
    if host['mgmt_addr'] == ('0.0.0.0'):
        tbparams = GmsTestGlobals.getTestbed()
        host['mgmt_addr'] = tbparams.testbed['parameters']['orchestrator']
    url = "https://" + host['mgmt_addr'] + "/gms/rest/" + GmsRestURL.AUTHENTICATION_LOGIN
    data = json.dumps({"user": host["login"], "password": host["password"]}).encode('utf-8')
    request = urllib.request.Request(url, data, {'Content-Type': 'application/json'})
    response = urllib.request.urlopen(request)
    # cookie = response.info().dict['set-cookie']
    cookie = ""
    for item in response.headers.items():
        if "Set-Cookie" in item:
            cookie = cookie + "," + item[1]
    if 'orchCsrfToken' in cookie:
        orch_csrf_token = re.findall(r'orchCsrfToken=.*?;', cookie)[0]
        gms_session_id = re.findall(r'(gmsSessionID=.*?);', cookie)[0]
        cookie = orch_csrf_token + gms_session_id
    logger.info("Login to GMS Rest. Cookie: %s" % cookie)
    return cookie


def closeGmsRestSession(cookie):
    host = GmsTestGlobals.getGMSHost()
    if host['mgmt_addr'] == ('0.0.0.0'):
        tbparams = GmsTestGlobals.getTestbed()
        host['mgmt_addr'] = tbparams.testbed['parameters']['orchestrator']
    url = "https://" + host['mgmt_addr'] + "/gms/rest/" + GmsRestURL.AUTHENTICATION_LOGOUT
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    if 'orchCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'orchCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
    response = urllib.request.urlopen(request)
    logger.info("Logout GMS Rest.")


def getGmsRestSession(tail_url):
    global GMS_CURRENT_VERSION
    if not GMS_CURRENT_VERSION:
        getGmsVersion()
    logger.info("GMS version is: %s" % GMS_CURRENT_VERSION['current'])
    cookie = createGmsRestSession()
    host = GmsTestGlobals.getGMSHost()
    if host['mgmt_addr'] == ('0.0.0.0'):
        tbparams = GmsTestGlobals.getTestbed()
        host['mgmt_addr'] = tbparams.testbed['parameters']['orchestrator']
    url = "https://" + host['mgmt_addr'] + "/gms/rest/" + tail_url
    logger.info("Get data from GMS Rest. URL:%s. Cookie:%s." % (url, cookie))
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    if 'orchCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'orchCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')

    try:
        response = urllib.request.urlopen(request)
    except urllib.error.HTTPError as e:
        target_info = _build_gms_target_info(host['mgmt_addr'], tail_url)
        raise EnhancedHTTPException(e, method="GET", target=target_info, payload=None)

    if response.getcode() == 204:       # no content in the response payload body if response code is 204
        results = response.read().decode()      # this will return empty string
    else:
        results = json.loads(response.read().decode())
    closeGmsRestSession(cookie)
    return results

def getGmsVersion():
    cookie = createGmsRestSession()
    host = GmsTestGlobals.getGMSHost()
    if host['mgmt_addr'] == ('0.0.0.0'):
        tbparams = GmsTestGlobals.getTestbed()
        host['mgmt_addr'] = tbparams.testbed['parameters']['orchestrator']
    url = "https://" + host['mgmt_addr'] + "/gms/rest/" + GmsRestURL.GMS_VERSIONS
    logger.info("Get data from GMS Rest. URL:%s. Cookie:%s." % (url, cookie))
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    if 'orchCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'orchCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
    response = urllib.request.urlopen(request)
    global GMS_CURRENT_VERSION
    GMS_CURRENT_VERSION = json.loads(response.read())
    closeGmsRestSession(cookie)

def getGmsCurrentVersion():
    logger.info("Get GMS Version")
    ver = getGmsRestSession(GmsRestURL.GMS_VERSIONS)
    logger.info('Versions: {0}'.format(ver))
    gms_version = ver['current']
    logger.info('GMS Current Version is {0}'.format(gms_version))
    return gms_version

def compareGMSVersion(compVer):
    curVer = getGmsCurrentVersion()
    return compareVersion(curVer, compVer)

def postGmsRestSession(tail_url, post_data):
    cookie = createGmsRestSession()
    host = GmsTestGlobals.getGMSHost()
    if host['mgmt_addr'] == ('0.0.0.0'):
        tbparams = GmsTestGlobals.getTestbed()
        host['mgmt_addr'] = tbparams.testbed['parameters']['orchestrator']
    url = "https://" + host['mgmt_addr'] + "/gms/rest/" + tail_url
    data = json.dumps(post_data).encode("utf-8")
    logger.info("Post data to GMS Rest. URL:%s. Cookie:%s. Data:%s." % (url, cookie, data))
    request = urllib.request.Request(url, data, {'Content-Type': 'application/json', 'Cookie': cookie})
    if 'orchCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'orchCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')

    try:
        response = urllib.request.urlopen(request)
    except urllib.error.HTTPError as e:
        target_info = _build_gms_target_info(host['mgmt_addr'], tail_url, post_data)
        raise EnhancedHTTPException(e, method="POST", target=target_info, payload=post_data)

    response_read = response.read().decode()
    try:
        results = json.loads(response_read)
        logging.info(" here is try... ")
    except Exception as e:
        logging.info(" except after json.load ... ")
        results = ""
    closeGmsRestSession(cookie)
    return results

def postGMSRestSessionFileUpload(tail_url, pem_file):
    """
    To upload pem file for the appliance in GMS
    """
    cookie = createGmsRestSession()
    host = GmsTestGlobals.getGMSHost()
    if host['mgmt_addr'] == ('0.0.0.0'):
        tbparams = GmsTestGlobals.getTestbed()
        host['mgmt_addr'] = tbparams.testbed['parameters']['orchestrator']
    url = "https://" + host['mgmt_addr'] + "/gms/rest/" + tail_url
    x_xsrf_token = re.findall(r'orchCsrfToken=(.*?);', cookie)[0]
    headers = {'Cookie': cookie, 'X-XSRF-Token': x_xsrf_token}
    files = {'qqfile': pem_file}
    response = requests.post(url, files=files, headers=headers, verify=False)
    if response.status_code != 200:
        raise Exception("Uploading pem file failed for appliance")
    closeGmsRestSession(cookie)

def putGmsRestSession(tail_url, put_data):
    cookie = createGmsRestSession()
    host = GmsTestGlobals.getGMSHost()
    if host['mgmt_addr'] == ('0.0.0.0'):
        tbparams = GmsTestGlobals.getTestbed()
        host['mgmt_addr'] = tbparams.testbed['parameters']['orchestrator']
    url = "https://" + host['mgmt_addr'] + "/gms/rest/" + tail_url
    data = json.dumps(put_data).encode("utf-8")
    logger.info("Put data to GMS Rest. URL:%s. Cookie:%s. Data:%s." % (url, cookie, data))
    request = urllib.request.Request(url, data, {'Content-Type': 'application/json', 'Cookie': cookie})
    if 'orchCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'orchCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
    request.get_method = lambda: 'PUT'

    try:
        response = urllib.request.urlopen(request)
    except urllib.error.HTTPError as e:
        target_info = _build_gms_target_info(host['mgmt_addr'], tail_url, put_data)
        raise EnhancedHTTPException(e, method="PUT", target=target_info, payload=put_data)

    closeGmsRestSession(cookie)


def deleteGmsRestSession(tail_url):
    cookie = createGmsRestSession()
    host = GmsTestGlobals.getGMSHost()
    if host['mgmt_addr'] == ('0.0.0.0'):
        tbparams = GmsTestGlobals.getTestbed()
        host['mgmt_addr'] = tbparams.testbed['parameters']['orchestrator']
    url = "https://" + host['mgmt_addr'] + "/gms/rest/" + tail_url
    logger.info("Delete data from GMS Rest. URL:%s. Cookie:%s." % (url, cookie))
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    if 'orchCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'orchCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
    request.get_method = lambda: 'DELETE'

    try:
        response = urllib.request.urlopen(request)
    except urllib.error.HTTPError as e:
        target_info = _build_gms_target_info(host['mgmt_addr'], tail_url)
        raise EnhancedHTTPException(e, method="DELETE", target=target_info, payload=None)

    closeGmsRestSession(cookie)


def doJsonSQL(sql, sqltype="select"):
    """
    gets sql result on GMS server's database.
    sqltype : "select" or "execute"
    sql : the SQL to be eexcuted
    return: when sqltype is "select", it returns a list of records.
            when sqltype is "execute", it returns the number of affected records
    """
    return postGmsRestSession(GmsRestURL.SQLEXECUTION, {"type": sqltype, "sql": sql})


class GmsRest(object):
    ###########################################
    #
    #         Interface Labels Rest Apis
    #
    ###########################################
    def getWANLabels(self, namekey=True):
        """
        return a dict of wan labels:
        namekey=True : {"MPLS":"1","Internet":"2","LTE":"3"}
        namekey=False: {"1":"MPLS","2":"Internet","3":"LTE"}
        """
        results = {}
        rest = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        for label in rest['wan']:
            if rest['wan'][label]['active']:
                if namekey:
                    results[rest['wan'][label]['name']] = label
                else:
                    results[label] = rest['wan'][label]['name']
        return results

    def getLANLabels(self, namekey=True):
        """
        return a dict of lan labels:
        namekey=True : {"Voice":"4","Data":"5"}
        namekey=False: {"4":"Voice","5":"Data"}
        """
        results = {}
        rest = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        for label in rest['lan']:
            if rest['lan'][label]['active']:
                if namekey:
                    results[rest['lan'][label]['name']] = label
                else:
                    results[label] = rest['lan'][label]['name']
        return results

    def pushLabels(self, nepk=None):
        """
        Push the active interface labels on Orchestrator to appliance
        nepk: Appliance primary key
              None, push to all appliances
        """
        if nepk == None:
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            nepks = [x['nePk'] for x in appliances]
        else:
            nepks = [nepk]
        for n in nepks:
            postGmsRestSession(GmsRestURL.INTERFACELABELS_NEPK % n, {})

    def changeInterfaceLabel(self, cur_setting, label_cfg, new_wan_label=None, new_lan_label=None):
        labels_dict = self.getLANLabels()
        wan_labels = self.getWANLabels()
        labels_dict.update(wan_labels)
        if cur_setting['sysConfig']['mode'] == 'bridge':
            for cfg in label_cfg:
                cur_setting['modeIfs'][0]["applianceIPs"][0]["brifs"][cfg]["label"] = labels_dict[labe_cfg[cfg]]
        if cur_setting['sysConfig']['mode'] == 'router':
            for mif in cur_setting['modeIfs']:
                if mif['ifName'] in list(label_cfg.keys()):
                    if label_cfg[mif['ifName']] == 'None':
                        mif['applianceIPs'][0]['label'] = '0'
                    else:
                        mif['applianceIPs'][0]['label'] = labels_dict[label_cfg[mif['ifName']]]
        return cur_setting

    def renameInterfaceLabels(self, exp_labels=None):
        exp_labels = ['MPLS', 'Internet', 'LTE', 'Voice', 'Data'] if exp_labels == None else exp_labels
        act_labels = list(self.getWANLabels().keys()) + list(self.getLANLabels().keys())
        if sorted(exp_labels) != sorted(act_labels):
            set_labels = {'wan': {}, 'lan': {}}
            for i, label in enumerate(exp_labels):
                interface = 'wan' if i <= 2 else 'lan'
                set_labels[interface].update({str(i + 1): {'name': label, 'active': True}})
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
            self.pushLabels()

    ###########################################
    #
    #         Overlay Rest Apis
    #
    ###########################################
    def addOverlay(self, data):
        """
        Add an overlay
        data: a dict, e.g. {"name": "test", "match": {"interfaceLabel": "4"}, "wanPorts": {"primary": ["1"],"backup": ["2"]},
                            "tunnelUsagePolicy": {"1": {"condition": 1,"links": ["1-1"]},"2": {"condition": 2,"links": ["1-1"]},
                                                  "3": {"condition": 1,"links": ["2-2"]},"4": {"condition": 2,"links": ["2-2"]}}}
              set name as "test", lan interface label as "Voice"(4), primary wan interface label as "MPLS"(1), backup wan interface label as "Internet"(2)
        return: id of the ovelay

        """
        def_data = {'name': data['name'],  # overlay name
                    'topology': {'topologyType': 1, 'hubs': []},  # topologyType: Mesh:1 ; Hub and Spoke:2
                    'match': {'interfaceLabel': '4'},  # interfaceLabel - label id; acl - acl name
                    'brownoutThresholds': {'loss': 0, 'latency': 0, 'jitter': 0},
                    'wanPorts': {'primary': [], 'backup': []},  # label id
                    'useBackupOnBrownout': False,  # Blackout:False ; Brownout:True
                    'crossConnect': False,
                    'bondingPolicy': 1,  # High availability:1 ; High quality:2 ; High throughput:3 ; High efficiency:4
                    'overlayFallbackOption': 3,  # Pass Through:1 ; Pass Through Unshaped:2 ; Drop:3
                    'trafficClass': '1',
                    'boostTraffic': False,
                    'internetPolicy': {}
                    }
        for key, d in list(data.items()):
            def_data[key] = d
        logging.info(def_data)
        id = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG, def_data)
        return id

    def getOverlays(self, id=None):
        """
        Get overlay(s)
        id: id of the overlay, return: a dict
            None, return: a list of overlays dict
        """
        if id == None:
            results = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        else:
            results = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % id)
        return results

    def updateOverlay(self, id, data):
        """
        Update an overlay
        id: id of the overlay
        data: a dict
        """
        curData = self.getOverlays(id)[0]
        for key, d in list(data.items()):
            curData[key] = d
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % id, curData)

    def delOverlays(self, id=None):
        """
        Delete overlay(s)
        id: id of the overlay, delete the specific overlay
            None, delete all existing overlays
        """
        if id == None:
            ols = self.getOverlays()
            ids = [x['id'] for x in ols]
        else:
            ids = [id]
        for i in ids:
            deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_ID % i)

    def setOverlayManager(self, mode=0):
        if mode:
            enabl = True
        else:
            enabl = False

        data = {"enable": enabl, "autoReclassifyValues": 60, "resetAllFlows": False,
                "tunnelMode": "", "ipsecPresharedKey": "", "pollingInterval": 300}
        url = GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS
        postGmsRestSession(url, data)

    def get_overlay_id(self, overlay):
        #get overlay id
        self.id_new = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG)
        id = ""
        for i in self.id_new:
            if i['name'] == overlay:
                id = i['id']
                return id
            else:
                continue
        if id == None:
            return False

    def setIpslaRuleOrchestration(self, status=False):
        cur_cfg = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        cur_cfg['enableIpslaRuleOrchestration'] = status
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, cur_cfg)

    ###########################################
    #
    #         Apply Overlays Rest Apis
    #
    ###########################################
    def addApplyOverlays(self, nepk=None, overlayid=None):
        """
        Add an Apply overlay
        overlayid is str or None
        nepk is str or None
        """
        if nepk == None:
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            nepks = [x['nePk'] for x in appliances]
        else:
            nepks = nepk if isinstance(nepk, list) else [nepk]

        if overlayid == None:
            ols = self.getOverlays()
            ids = [x['id'] for x in ols]
            overlay_data = [{"nePk": x, "overlayId": y} for x in nepks for y in ids]
        else:
            overlay_data = [{"nePk": x, "overlayId": overlayid} for x in nepks]
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, overlay_data)


    def addApplyOverlays_for_2_appliances_gms_93(self, nepk, overlayid=None):
        """
        Add an Apply overlay
        overlayid is str or None
        nepk is str or None
        """
        overlay_data = [
            {
                "nePk": nepk[0],
                "overlayId": overlayid
            },
            {
                "nePk": nepk[1],
                "overlayId": overlayid
            }
            ]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, overlay_data)


    def removeApplyOverlays_for_2_appliances_gms_93(self, nepk, overlayid=None):
        """
        Add an Apply overlay
        overlayid is str or None
        nepk is str or None
        """
        overlay_data = [
            {
                "nePk": nepk[0],
                "overlayId": overlayid
            },
            {
                "nePk": nepk[1],
                "overlayId": overlayid
            }
            ]

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_REMOVE, overlay_data)
    def getApplyOverlays(self):
        """
        Get Apply overlay(s)
        """
        results = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
        return results

    def removeApplyOverlay(self, nepk=None, overlayid=None):
        """
        Delete Apply overlay(s)
        overlayid is str or None
        nepk is str 0r None
        """
        if overlayid == None and nepk == None:
            overlays_dic = self.getApplyOverlays()
            for key in list(overlays_dic.keys()):
                for nepk in overlays_dic[key]:
                    deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION_ID_NEPK % (key, nepk))
        else:
            deleteGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION_ID_NEPK % (overlayid, nepk))
        time.sleep(10)

    ###########################################
    #
    #         Deployment Profiles Rest Apis
    #
    ###########################################
    def getDeploymentProfiles(self, name):
        profile = [x for x in getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG) if x['name'] == name][0]
        wanlabels = self.getWANLabels(namekey=False)
        lanlabels = self.getLANLabels(namekey=False)
        wanlabels[''] = 'None'
        lanlabels[''] = 'None'
        hdn_map = {'0': 'Allow All', '1': 'Harden', '2': 'Stateful'}
        nat_map = {'auto': True, 'none': False}
        results = []
        if profile['config']['sysConfig']['mode'] == 'bridge':
            for ifs in profile['config']['modeIfs']:
                if_entry = []
                for ips in ifs['applianceIPs']:
                    vlan = ips['vlan'] if 'vlan' in ips else ''
                    for key in ips['brifs']:
                        if ips['brifs'][key]['lanSide']:
                            lan_label = lanlabels[ips['brifs'][key]['label']]
                            lanif = key
                        if ips['brifs'][key]['wanSide']:
                            wan_label = wanlabels[ips['brifs'][key]['label']]
                            wanif = key
                            hdn = hdn_map[ips['brifs'][key]['harden']]
                            nat = ips['brifs'][key]['behindNAT']
                            if nat in list(nat_map.keys()): nat = nat_map[ips['brifs'][key]['behindNAT']]
                    if_entry.append([lanif, lan_label, vlan, wan_label, hdn, nat, wanif])
                results.append(if_entry)
        elif profile['config']['sysConfig']['useMgmt0']:
            results.append(wanlabels[profile['config']['modeIfs'][0]['applianceIPs'][0]['label']])
            results.append(nat_map[profile['config']['modeIfs'][0]['applianceIPs'][0]['behindNAT']])
        else:
            lan_side = []
            wan_side = []
            for ifs in profile['config']['modeIfs']:
                for ips in ifs['applianceIPs']:
                    ifname = ifs['ifName']
                    vlan = str(ips['vlan']) if 'vlan' in ips else ''
                    if 'wanSide' in ips and ips['wanSide']:
                        label = wanlabels[ips['label']]
                        hdn = hdn_map[ips['harden']]
                        nat = ips['behindNAT']
                        if nat in list(nat_map.keys()): nat = nat_map[ips['behindNAT']]
                        wan_side.append([ifname, vlan, label, hdn, nat])
                    else:
                        label = lanlabels[ips['label']]
                        lan_side.append([ifname, vlan, label])
            results = [lan_side, wan_side]
        return results

    def delDeploymentProfile(self):
        """
        Delete deploymentprofile(s)
        idname: id of the deployment profile
        """
        idname = [x['id'] for x in getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)]
        logger.info("get the idname: %s" % idname)
        for i in idname:
            deleteGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG_ID % i)

    def addDeploymentProfile(self, name, config=None):
        if config:
            cfg = config
        else:
            cfg = {"sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "", "maxInBW": "",
                                 "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False, "inline": True,
                                 "license": {"ecPlus": False, "ecBoost": False, "ecBoostBW": ""}}, "modeIfs": [
                {"devNum": "rtr0", "ifName": "lan0", "applianceIPs": [
                    {"ip": "", "mask": "", "vlan": "", "subif": None, "wanNexthop": "", "wanSide": False,
                     "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                     "maxBW": {"inbound": "", "outbound": ""}, "dhcpd": {"type": "", "server": {"prefix": "", "mask": 0,
                                                                                                "startOffset": 0,
                                                                                                "endOffset": 0,
                                                                                                "ipStart": "",
                                                                                                "ipEnd": "",
                                                                                                "defGwEnable": False,
                                                                                                "gw": [""], "dns": [],
                                                                                                "ntpd": [],
                                                                                                "netbios": [],
                                                                                                "netbiosNodeType": "",
                                                                                                "maxLease": 0,
                                                                                                "defaultLease": 0,
                                                                                                "options": {},
                                                                                                "host": {}},
                                                                         "relay": {"dhcpserver": [""],
                                                                                   "option82": False,
                                                                                   "option82_policy": ""}}}]},
                {"devNum": "rtr1", "ifName": "wan0", "applianceIPs": [
                    {"ip": "", "mask": "", "vlan": "", "subif": None, "wanNexthop": "", "wanSide": True,
                     "lanSide": False, "dhcp": False, "harden": 1, "behindNAT": "none", "label": "",
                     "maxBW": {"inbound": "", "outbound": ""}, "dhcpd": {"type": "", "server": {"prefix": "", "mask": 0,
                                                                                                "startOffset": 0,
                                                                                                "endOffset": 0,
                                                                                                "ipStart": "",
                                                                                                "ipEnd": "",
                                                                                                "defGwEnable": False,
                                                                                                "gw": [""], "dns": [],
                                                                                                "ntpd": [],
                                                                                                "netbios": [],
                                                                                                "netbiosNodeType": "",
                                                                                                "maxLease": 0,
                                                                                                "defaultLease": 0,
                                                                                                "options": {},
                                                                                                "host": {}},
                                                                         "relay": {"dhcpserver": [""],
                                                                                   "option82": False,
                                                                                   "option82_policy": ""}}}]}],
                   "dpRoutes": []}
        postGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG, {"id": "", "name": name, "config": cfg})

    ###########################################
    #
    #         Tunnel groups Rest Apis
    #
    ###########################################
    def removeApplyTunnelGroups(self, nepk=None, tgid=None):
        if tgid == None and nepk == None:
            tg_dic = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION)
            for key in list(tg_dic.keys()):
                for nepk in tg_dic[key]:
                    deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION_ID_NEPK % (key, nepk))
        else:
            deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION_ID_NEPK % (tgid, nepk))
        time.sleep(10)

    def addApplyTunnelGroups(self, nepk=None, tgid=None):
        if tgid == None and nepk == None:
            tg_dic = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION)
            for key in list(tg_dic.keys()):
                for nepk in tg_dic[key]:
                    postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION_ID_NEPK % (key, nepk))
        else:
            postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ASSOCIATION_ID_NEPK % (tgid, nepk))
        time.sleep(10)

    def delTunnelGroups(self, tgid=None):
        if tgid == None:
            ids = [x['id'] for x in getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)]
        else:
            ids = [tgid]
        for i in ids:
            deleteGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS_ID % i)

    def addTunnelGroup(self, data):
        """
        Add a tunnel group
        data: a dict, e.g.
            data = { "name": "",
                "topology": {"topologyType": 1,"hubs": []},
                "crossConnect": False,
                "useAllAvailableInterfaces": False,
                "wanPorts": ["1","2"]}
        return: id of the ovelay
        """
        def_data = {'name': data['name'],
                    'topology': {'topologyType': 1, 'hubs': []}, 'crossConnect': False,
                    'useAllAvailableInterfaces': False, 'wanPorts': ["1", "2"]}
        # set def_data with data
        for key, d in list(data.items()):
            def_data[key] = d
        postGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS, def_data)
        tgList = getGmsRestSession(GmsRestURL.GMS_TUNNEL_GROUPS)
        return tgList[0]['id']

    ###########################################
    #
    #         Upgrade Appliance Rest Apis
    #
    ###########################################
    def upgradeAppliances(self, version, ne_list=None, url=False):
        if ne_list:
            nepks = ne_list
        else:
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            nepks = [x['nePk'] for x in appliances]
        if url:
            image = ("http://" + lab_credentials.get('ip_0494') + "/builds/latest/image-") + version + ".img"
        else:
            image = 'image-%s.img' % version
        data = {'neList': nepks, 'installOption': 'install_reboot', 'imageName': image, 'version': version,
                'fromPortal': False, "usingUrl": url}
        task = postGmsRestSession(GmsRestURL.UPGRADEAPPLIANCES, data)
        logger.info("Upgrade task: %s" % task)
        i = 0
        while i < 20:
            time.sleep(60)
            info = getGmsRestSession(GmsRestURL.ACTION_STATUS % '?key=' + task['clientKey'])
            logger.info("Upgrade status info: %s" % info)
            completeApps = [x for x in info if x['completionStatus']]
            if len(completeApps) >= len(nepks):
                logger.info("All %s appliances upgraded" % len(nepks))
                break
            i += 1
        return i < 20

    # use GMS rest API to send appliance Rest API command
    def switchAppliancesImageByUrl(self, ne_list=None):
        imageVersion = []
        if ne_list:
            nepks = ne_list
        else:
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            nepks = [x['nePk'] for x in appliances]

        # get appliance next_boot partition, switch and reboot
        for nepk in nepks:  # APPLIANCE_URL = "/appliance/%s/%s"
            url = "softwareVersions"
            task = getGmsRestSession(GmsRestURL.APPLIANCE_URL % (nepk, url))
            for tA in task:
                if tA['active'] == False:
                    imageVersion.append(tA['build_version'])
                    partitionId = tA['partition']
            url = "switchPartition/%s" % partitionId
            data = {}
            task = postGmsRestSession(GmsRestURL.APPLIANCE_URL % (nepk, url), data)

            if 0:
                # Reset the appliance
                url = "reboot"
                data = {"clear_nm": True, "delay": 1, "empty_db": False,
                        "empty_db_err": False, "next_partition": False,
                        "reboot_type": "Normal", "save_db": False,
                        "applyBeforeReboot": {"hostname": ""}
                        }
                task = postGmsRestSession(GmsRestURL.APPLIANCE_URL % (nepk, url), data)
            else:
                task = self.rebootApplianceByUrl(nepk)
        logger.info("Upgrade task: %s" % task)
        # Fixme EK, bug returning final not the initial version
        return imageVersion

    def rebootApplianceByUrl(self, nepk):
        # Reset the appliance
        url = "reboot"
        data = {"clear_nm": True, "delay": 1, "empty_db": False,
                "empty_db_err": False, "next_partition": False,
                "reboot_type": "Normal", "save_db": False,
                "applyBeforeReboot": {"hostname": ""}
                }
        task = postGmsRestSession(GmsRestURL.APPLIANCE_URL % (nepk, url), data)
        return task

    def appliancePortalStatus(self, ne_list=None):

        portalKey = []
        if ne_list:
            nepks = ne_list
        else:
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            nepks = [x['nePk'] for x in appliances]

        # get appliance next_boot partition, switch and reboot
        for nepk in nepks:  # APPLIANCE_URL = "/appliance/%s/%s"
            url = "spPortal/status"
            try:
                task = getGmsRestSession(GmsRestURL.APPLIANCE_URL % (nepk, url))
                if len(task['portalReachability']) > 1:
                    for tA in task:
                        portalKey.append(tA['uuid'])
            except:
                logger.info("Appliance %s not up yet" % nepk)
                pass
        return portalKey

    def getApplianceAlarmById(self, nepk):
        # nepk is list of appliance IDs
        data = {"nePks": [nepk]}
        alarms = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_ACTIVE_MAX5, data)
        return alarms

    ###########################################
    #
    #         Flows Rest Apis
    #
    ###########################################
    def getAllApplianceFlows(self):

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks = [x['nePk'] for x in appliances]
        hNames = [x['hostName'] for x in appliances]
        for nepk, hname in zip(nepks, hNames):
            af1 = getGmsRestSession(GmsRestURL.FLOW % nepk)
            logger.info("Flow stats for %s: %s" % (hname, af1))
        return

    def getApplianceFlows(self, nepk):
        af1 = getGmsRestSession(GmsRestURL.FLOW % nepk)
        return af1



    def resetApplianceFlows(self, nepk, fId):
        data = {"spIds": [fId]}
        postGmsRestSession(GmsRestURL.FLOW_RESET % nepk, data)

    def getAppliancesNepk(self, hName):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'] == hName:
                nepk = app['nePk']
        return nepk

    def getAllApplianceImageVersions(self):
        imageVersion = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        hNames = [x['hostName'] for x in appliances]
        nepks = [x['nePk'] for x in appliances]
        for nepk, hname in zip(nepks, hNames):
            iVer = getGmsRestSession(GmsRestURL.APPLIANCE_SW_VERSION % (nepk, False))
            # app['hostName']
            for iV in iVer:
                if iV['active'] == True:
                    imageVersion.append(iV['build_version'])
            logger.info("Image stats for %s: %s" % (hname, iVer))
        return imageVersion

    def waitForApplianceBackOnline(self, totalHosts, ne_list=None):
        imageVersion = []
        i = 0
        while i < 20:
            dCnt = 0
            time.sleep(60)
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            nepks = [x['nePk'] for x in appliances]
            # get appliance next_boot partition, switch and reboot
            for nepk in nepks:  # APPLIANCE_URL = "/appliance/%s/%s"
                url = "hello"
                try:
                    task = getGmsRestSession(GmsRestURL.APPLIANCE_URL % (nepk, url))
                    if len(task['hostname']) > 1:
                        logger.info("Appliance %s id up" % nepk)
                        dCnt += 1
                except:
                    logger.info("Appliance %s not up yet" % nepk)
                    pass
            if dCnt >= totalHosts:
                logger.info("All %s appliances upgraded" % totalHosts)
                break
            logger.info("Wait 60 sec and check again")
            i += 1


    def resyncAppliances(self, ne_list=None):
        if ne_list:
            nepks = ne_list
        else:
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            nepks = [x['nePk'] for x in appliances]
        data = {"ids": [nepks]}
        task = postGmsRestSession(GmsRestURL.APPLIANCE_RESYNC, data)
        logger.info("Resync task: %s" % task)
        i = 0
        dCnt = 0
        totalApps = len(nepks)
        while i < 20:
            time.sleep(60)
            info = getGmsRestSession(GmsRestURL.ACTION_STATUS % '?key=' + task['clientKey'])
            logger.info("Upgrade info: %s" % info)
            for inst in info:
                if inst['completionStatus']:
                    dCnt += 1
            if dCnt >= totalApps:
                logger.info("All %s appliances upgraded" % totalApps)
                break
            i += 1
        return i < 20

    ###########################################
    #
    #         Subnets Rest Apis
    #
    ###########################################
    # subnet=<redacted-ip>/24
    # local, advert, exclude=true or false
    # metric=interger 0 to 666
    def setApplianceSubnet(self, nepk, subnet, local, advert, exclude, metric, comment="Added by Selenium"):
        data = {"ipv4": {
            subnet: {"local": local, "advert": advert, "exclude": exclude, "metric": metric, "comment": comment}}}
        postGmsRestSession(GmsRestURL.SUBNET_CONFIG % nepk, data)

    # local, auto = true or false
    def setApplianceGlobalSubnets(self, nepk, use, local):
        data = {"auto_subnet": {"self": use, "add_local": local}}
        postGmsRestSession(GmsRestURL.SUBNETS_OPTIONS % nepk, data)

    ##########################################
    #
    # Template groups APIs
    #
    ##########################################
    @staticmethod
    def clearAllTemplate():
        cur_temps = getGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE)
        for app_temp in list(cur_temps.keys()):
            if cur_temps[app_temp] != []:
                postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE + app_temp, {"templateIds": []})

    @staticmethod
    def applyDefaultTemplate():
        cur_temps = getGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE)
        for app_temp in list(cur_temps.keys()):
            detail_url = GmsRestURL.TEMPLATE_APP_ASSOCIATE + app_temp
            if cur_temps[app_temp] != []:
                postGmsRestSession(detail_url, {"templateIds": []})
            postGmsRestSession(detail_url, {"templateIds": ["Default Template Group"]})

    ##########################################
    #
    # Remote Authentication
    #
    ##########################################
    def removeAllAuthentication(self):
        auth = getGmsRestSession(GmsRestURL.GMS_REMOTE_AUTH)
        if 'RADIUS' in auth:
            deleteGmsRestSession(GmsRestURL.GMS_REMOTE_AUTH + '/RADIUS')
        if 'TACACS+' in auth:
            deleteGmsRestSession(GmsRestURL.GMS_REMOTE_AUTH + '/TACACS+')
        for oid in auth['OAuth']:
            deleteGmsRestSession(GmsRestURL.GMS_REMOTE_AUTH + '/OAuth/' + oid)

    ##########################################
    #
    # RBAC
    #
    ##########################################
    def removeAllRbac(self):
        rbac_asgn = getGmsRestSession(GmsRestURL.RBAC_ASSIGNMENT)
        for asgn in rbac_asgn:
            deleteGmsRestSession(GmsRestURL.RBAC_ASSIGNMENT + '/' + asgn['username'])
        rbac_asset = getGmsRestSession(GmsRestURL.RBAC_ASSET)
        for asset in rbac_asset:
            deleteGmsRestSession(GmsRestURL.RBAC_ASSET + '/' + asset)
        rbac_role = getGmsRestSession(GmsRestURL.RBAC_ROLE)
        for role in rbac_role:
            deleteGmsRestSession(GmsRestURL.RBAC_ROLE + '/' + role)
