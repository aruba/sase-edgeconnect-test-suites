import urllib.request, urllib.error, urllib.parse
import json
import copy
import time
import re
from api.common.globals import ApMgmGlobals
from api.common.http_exceptions import EnhancedHTTPException
import logging
logger=logging.getLogger(__name__)

import ssl
ssl._create_default_https_context = ssl._create_unverified_context

class RestURL(object):
    ACLS = "acls"
    ACLS_ACLNAME = "acls/%s"
    ACTION = "action"
    ADDMULTIPLETUNNELS = "addMultipleTunnels"
    ALARM = "alarm"
    ALARM_DESC = "alarm/description2"
    ALARM_CLEARANCE = "alarm/clearance"
    AUTHENTICATION = "authentication"
    APPLICATION_TAGS = "applicationTags"
    ADMIN_DISTANCE = 'adminDistance'
    APP_DEFINITION_PORT_PROTOCOL_GET = "portProtocolClassification"
    APP_DEFINITION_DOMAIN_NAME_GET = "dnsClassification"
    BANNERS = "banners"
    BFD_CONFIG = "bfd/config/vrfs/%s"
    BFD_STATE = "bfd/state/vrfs"
    BGP_CONFIG = "bgp/config/system"
    BGP_CONFIG_VRF0 = "bgp/config/vrfs/0/system"											
    BGP_CONFIG_NEIGHBOR = "bgp/config/neighbor"
    BGP_CONFIG_NEIGHBOR_NEIGHBORID = "bgp/config/neighbor/%s"
    BGP_STATE = "bgp/state"
    VRF_BGP_CONFIG = "bgp/config/vrfs/%s/system"
    VRF_BGP_CONFIG_NEIGHBOR = "bgp/config/vrfs/%s/neighbor"
    VRF_BGP_STATE = "bgp/vrfs/%s/state"                                        
    BONDEDTUNNELS_CONFIG = "bondedTunnels/config"
    BONDEDTUNNELS_CONFIG_ID = "bondedTunnels/config/%s"
    BONDEDTUNNELS_DELETE_MULTI = "bondedTunnels/deleteMultiple"
    BRANCH_NAT_RULES = "nat/maps"
    BUILTIN_APPS = "builtinApps"
    BUILTIN_APPS_PORTS = "builtinAppsWithPorts"
    CLOUD_APPLICATIONS_CONFIG = "cloudApplications/config"
    CLOUD_APPLICATIONS_MONITOR = "cloudApplications/monitor"
    DATETIME = "datetime"
    DEBUG_FILES = "debugFiles"
    DEBUG_FILES_GENERATE = "debugFiles/debugDump/generate?"													   
    DELETEMULTIPLETUNNELS = "deleteMultipleTunnels"
    DEPLOYMENT = "deployment"
    DEPLOYMENT_VALIDATE = "deployment/validate"
    DISKS = "disks"
    DNS = "resolver"
    DNSCACHE_CONFIG = "dnsCache/config"
    DSCP_STATS = "stats/aggregate/dscp"
    DHCP_LEASES = "dhcpd/leases"
    FLOWS = "flows?filter=all&uptime=anytime"
    FLOWS_ACTIVE_LAST5M = "flows?filter=all&uptime=&maxFlows=7000"
    FLOWS_LAST5 = "flows?filter=all&uptime=last5m&&&&&&&&&&"
    FLOWS_S1 = "flows?filter=all&uptime=anytime&bytes=total&application=&traffic=all&ip1=%s&ip2=%s&port1=&port2=&protocol=&vlan=&tunnelNameList=&maxFlows=7000"
    FLOWS_S2 = "flows?filter=all&uptime=term5m&&&&&&&&&&"
    FLOWS_S3 = "flows?filter=all&uptime=anytime&ip1=%s&&ip2=%s&&&&protocol=icmp&&&"
    FLOWS_S4 = "flows?filter=all&uptime=last5m&ip1=%s&&ip2=%s&&&&&&&"
    FLOWS_S1_93 = "flows?filter=all&uptime=anytime&bytes=total&application=&traffic=all&ip1=%s&ip2=%s&port1=&port2=&protocol=&vlan=&tunnelNameList=&maxFlows=7000&"
    FLOW_DETAILS = "flowDetails"
    FLOW_DETAILS2 = "flowDetails2/?id=%s&seq=%s"
    FLOW_REDIRECTION_CONFIG = "flowRedirection/config"
    FLOW_REDIRECTION_STATE = "flowRedirection/state"
    FLOW_RECLASSIFICATION = "flowsReClassification"
    FLOW_RESET = "flowsReset"
    ENDED_FLOWS = "flows?filter=all&uptime=term%s"
    GETMULTIPLETUNNELS = "getMultipleTunnels"
    GETSTATEMULTIPLETUNNELS = "getStateMultipleTunnels"
    GMS_REACHABILITY = "gms"
    HOSTNAME = "hostname"
    HTTPSCERTIFICATE_DATA = "httpsCertificate/validation"
    HTTPSCERTIFICATE_CONFIG = "httpsCertificate/config"
    IDS_EVENTS = "idsips/events"
    IDS_STATS = "idsips/stats"
    INIT_NAT_RULES = "internal/cn/tunneld/nat_map/state/init_rules"
    INIT_OPT_RULES = "internal/cn/tunneld/opt_map/state/init_rules"
    INIT_QOS_RULES = "internal/cn/tunneld/qos_map/state/init_rules"
    INIT_ROUTE_RULES = "internal/cn/tunneld/route_map/state/init_rules"
    INTERFACES = "interfaces"
    INTERFACES_BRIDGE = "interfaces/bridge"
    INTERFACES_LABELS = "interfaceLabels"
    INTERNALSUBNETS = "internalSubnets"
    INTERNALSUBNETS2 = "internalSubnets2"
    INTERNAL_JSOND_SECURITY = "internal/cn/jsond/config/security"
    SECURITY_ADVANCED_SETTINGS = "security/advancedSettings"
    IPSLA_CONFIG_MANAGERS = "ipsla/config/managers"
    IPSLA_STATE_MANAGERS = "ipsla/state/managers"
    LICENSE = "license"
    LINK_BONDING = "virtualif/linkBonding/config"
    LOGGING = "logging"
    LOGGING_CONFIG = "logging/config"
    LOGGING_REMOTE = "logging/remote"
    LOOPBACK = "virtualif/loopback"
    VTI = "virtualif/vti"
    VTI_DELETE = "virtualif/vti/%s"
    MANAGE_INTERFACE = "managementInterface"
    MANAGEMENT_SERVICES = "mgmtServices"                                    
    MULTICAST_CONFIG = "multicast/config"
    MULTICAST_ENABLE = "multicast/enable"
    MULTICAST_INTERFACES = "multicast/state/interfaces"
    MULTICAST_ROUTES = "multicast/state/routes"
    MULTICAST_NEIGHBORS = "multicast/state/neighbors"
    NAC = "nac"
    NACD_STATUS = "nacd_status"
    NAT_ALL = "natAll"
    NAT_MAPS = "natMaps"
    NAT_PRIORITY="nat/maps/%s/prio/%s"
    NAT_POOL="nat/natPools/%s"
    NAT_POOL_1="nat/natPools"				 
    NAT_POOL_POST="nat/natPools"
    NAT_SET_MAPS = "nat/maps"
    NAT_MAPS_MAPNAME="nat/maps/%s"                              
    NETFLOW = "netFlow"
    NETFLOWSTAT = "netFlowStat"
    NETWORK_INTERFACES = "networkInterfaces"
    NETWORK_ROUTES = "networkRoutes"
    NEXTHOP = "nexthops"
    NEXTHOPTUNNELS_CONFIG="nextHopTunnels/config"
    OPTIMIZATION_MAPS = "optimizationMaps"
    OPTIMIZATION_MAP_DELETE = "optimizationMaps/deleteMultiple"
    OPTIMIZATION_MAPS_DELETE = "optimizationMaps/deleteMultiple"
    OVERLAYS_CONFIG = "overlays3/config"
    #OVERLAYS_CONFIG = "overlays2/config"
    OSPF_CONFIG_SYSTEM = "ospf/config/system"
    OSPF_CONFIG_INTF = "ospf/config/interfaces"
    OSPF_CONFIG_INTF_VRF0 = "ospf/config/vrfs/0/interfaces"													   
    OSPF_CONFIG_AREA = "ospf/config/areas"
    OSPF_CONFIG_SYSTEM_VRF = "ospf/config/vrfs/%s/system"
    OSPF_CONFIG_SYSTEM_VRF0 = "ospf/config/vrfs/0/system"													 
    OSPF_INTERFACES_VRF = "ospf/config/vrfs/%s/interfaces"
    OSPF_CONFIG_AREAS_VRF = "/ospf/config/areas?segment=%s"
    OSPF_AREA_SEGMENT0 = "ospf/config/areas?segment=0"												  
    PEER_PRIORITY = "peerPriorityList/config"
    PEER_PRIORITY2 = "peerPriorityList2/config"
    PEERS = "/peers"
    PPPOE_CONFIG = "virtualif/pppoe/config"
    PPPOE_STATE = "virtualif/pppoe/state"
    PPPOE_DELETE = "virtualif/pppoe/%s"
    QOS_MAPS = "qosMaps"
    REALTIME_STATS = "/stats/realtimeStats"
    REALTIME_STATS1 = "stats/realtimeStats"
    ROUTE_MAPS = "routeMaps"
    ROUTE_MAP_DELETE = "/routeMaps/deleteMultiple"
    ROUTE_REDIST_MAP_SS_OUT = "redistributionMaps?mapType=subshare-out"
    ROUTE_REDIST_MAP_OSPF_OUT = "redistributionMaps?mapType=ospf-out"
    ROUTE_REDIST_MAP_BGP_OUT = "redistributionMaps?mapType=bgp-outbound"
    ROUTE_REDIST_MAP_BGP_IN = "redistributionMaps?mapType=bgp-inbound"
    SAAS_SERVID_SAASID = "internetDb/serviceIdToSaasId"
    SAAS_SERVID_SAASAPP = "internetDb/serviceIdToSaasId/saasApps"
    SAAS_OPT_CONFIG = "cloudApplications/config"
    SAAS_OPT_MONITOR = "cloudApplications/monitor"
    SAVE_CHANGES = "saveChanges"
    SECURITY_MAPS = "securityMaps"
    DELETE_SECURITY_MAPS = "securityMaps/%s/%s"
    SECURITY_MAPS_SETTINGS = "securityMapsSettings"
    SERVICEID_TO_SAASID = "internetDb/serviceIdToSaasId%s"
    SCALARS = "scalars"
    SHAPERS = "shapers"
    SHAPERS_DEFAULT = "shapers/default"
    SHAPERS_INBOUND = "inboundShapers"
    SHAPERS_PASSTHROUGH = "tunnels/pass-through"
    SHAPERS_WAN = "shapers/wan"
    SNMP = "snmp"
    SOFTWARE_VERSIONS = "softwareVersions"
    SPPORTAL_CONFIG = "spPortal/config"
    SPPORTAL_CONNECTIVITY = "spPortal/connectivity"
    SPPORTAL_LICENSES_EC = "spPortal/licenses/ec"
    SPPORTAL_LICENSES_TOKENS = "spPortal/licenses/tokens"
    SPPORTAL_REGISTER = "spPortal/register"
    SPPORTAL_STATUS = "spPortal/status"
    SSLCACERTS = "sslCACerts"
    SSLCACERTS_VALIDATION = "sslCACert/validation"
    SSLCERTS = "sslCerts"
    SSLCERTS_Data = "sslCertData"
    SSLSUBSTITUTECERT = "sslSubstituteCert"
    SSLSUBSTITUTECERT_CREATE = "sslSubstituteCert/csr"
    SSLSUBSTITUTECERT_EXPORT = "sslSubstituteCert/export"
    SSLSUBSTITUTECERT_VALIDATION = "sslSubstituteCert/validation"
    SUBNETS_ALL = "subnets/all"
    SUBNETS3_ALL = "subnets3/all"
    SUBNETS_CONFIGURED = "subnets2/configured"
    SUBNETS3_CONFIGURED = "subnets3/configured"
    SUBNETS3_CONFIGURED_ADDMULTIPLE = "subnets3/configured/addMultiple"
    SUBNETS_STATE_PEERSINFO = "subnets/state/peersInfo"
    SYSTEM = "system"
    SYSTEM_INFO = "systemInfo"
    TCA_SYSTEM = "tca/system"
    TCA_TUNNEL = "tca/tunnel"
    TIME = "time"
    THIRD_PARTY_TUNNELS_ALLIDS = "thirdPartyTunnels/allIDs"
    THIRD_PARTY_TUNNELS_ALIASES = "thirdPartyTunnels/aliases"
    THIRD_PARTY_TUNNELS_CONFIG = "thirdPartyTunnels/config"
    THIRD_PARTY_TUNNELS_STATE = "thirdPartyTunnels/state"
    THIRD_PARTY_TUNNELS_DELETE = "thirdPartyTunnels/deleteMultiple"
    THIRD_PARTY_TUNNELS_GET_MULTIPLE = "thirdPartyTunnels/getMultiple"
    TRAFFIC_CLASS = "trafficclass"
    TRAFFIC_CLASS_STATS = "stats/aggregate/trafficClass"
    TUNNELS = "tunnels"
    TUNNELS_ID = "tunnels/%s"
    TUNNELALLIDS = "tunnelAllIDs"                            
    TUNNELS_DEFAULT = "tunnels/default"
    TUNNELS_FLOW = "stats/aggregate/tunnel"
    TUNNELS_CONFIG_AND_STATE = "tunnelsConfigAndState"
    TUNNELS_AUTO_DISCOVER_MTU = "tunnelsAutoDiscoverMtu"
    UPGRADE_SOFTWARE_STATUS = "upgradeSoftware/status"
    USERS = "users"
    USER_APPS = "userApps"
    USER_APP_GROUPS = "userAppGroups"
    VRRP = "vrrp"
    WANNEXTHOPHEALTH_CONFIG = "wanNextHopHealth/config"
    WCCP = "wccp/config/group"
    WEB_CONFIG = "webconfig"
    DNS_CLASSIFICATION = "dnsClassification"
    DNS_PROXY = "dnsProxy/config"
    DNS_PROXY_DELETE = "dnsProxy/config/%s"
    CLEAR_DNS_PROXY_CACHE = "dnsProxy/action/clearCache"
    INBOUND_PORT_FORWARDING = "portForwarding"
    INBOUND_PORT_FORWARDING2 = "portForwarding2"
    VRF_INBOUND_PORT_FORWARDING = "portForwarding2"                                               
    TUN_GLOBAL_CONFIG= "tunGlobalConfig"
    TUN_SRC_END = "tunnelSourceEndpoints"
    REBOOT = "reboot"
    METER_FLOW_CLSS= "meterFlowClassification"
    IP_INTELLIGENCE_DETAIL="internetDb/ipIntelligenceClassification/detail%s%s"
    IPSEC_UDP_Ports = "system/ipsecUdpPorts"
    TUNNEL_ALIASES = "tunnelAliases?limit=20000&"
    TUNNEL_ALIASES_ID = "tunnelAliases?limit=20000&matchingAlias=%s"
    BONDEDTUNNELS_ALIASES = "bondedTunnels/aliases?limit=20000&"
    BONDEDTUNNELS_ALIASES_ID = "bondedTunnels/aliases?limit=20000&matchingAlias=%s"
    ZONES = "zones?deleteDependencies=true"
    ZONES_NEXTID="zones/nextId"
    ZONESGET = "zones"
    REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT = "redistributionMaps?mapType=subshare-out"
    REDISTRIBUTION_MAPTYPE_OSPF_OUT = "redistributionMaps?mapType=ospf-out"
    REDISTRIBUTION_MAPTYPE_BGP_IN = "redistributionMaps?mapType=bgp-inbound"
    REDISTRIBUTION_MAPTYPE_BGP_OUT = "redistributionMaps?mapType=bgp-outbound"
    BGP_CONFIG_VRF = "bgp/config/vrfs/%s/system"
    BGP_CONFIG_NEIGHBOR_VRF0 = "bgp/config/vrfs/0/neighbor"													   
    BGP_CONFIG_NEIGHBOR_VRF = "bgp/config/vrfs/%s/neighbor"
    VRF_SEGMENTS = "vrf/config/segments"
    ALL_ZONES = "zones"
    VRF_SNAT_MAP = "vrf/config/snatMaps"
    VRF_DNAT_MAP = "vrf/config/maps"
    VRF_SUBNETS3_CONFIGURED = "subnets3/configured/vrfs/%s"
    THIRDPARTY_TUNNEL_ALIASES = "thirdPartyTunnels/aliases??limit=20000&"
    VRF_OSPF_CONFIG_SYSTEM = "ospf/config/vrfs/%s/system"
    VRF_OSPF_CONFIG_INTF = "ospf/config/vrfs/%s/interfaces"
    VRF_OSPF_CONFIG_AREAS = "/ospf/config/areas?segment=%s"
    VRF_OSPF_NEIGHBOR_STATE = "/ospf/state/vrfs/%s/neighbors"
    VRF_SUBNETS3_ALL = "/subnets3/all/vrfs/%s"
    DSCP_OVERRIDE = "qosMaps/dscpOverride"
    LINK_AGGREGATION = "/virtualif/linkBonding/config"
    LINK_AGGREGATION_STATE = "/virtualif/linkBonding/state"													   
    INTERFACES_DEPLOYMENT = "interfaces/deployment"
    BGP_CONFIG_GLOBAL = "bgp/config/system/global"
    VXLAN_CONFIG = "vxlan/config"
    VXLAN_SEGVNIMAP = "vxlan/segVniMap"
    VXLAN_STATE = "vxlan/state"
    FPP_PROTECTION_PROFILES = "security/ddos/protectionProfile"
    FPP_PROTECTION_PROFILES_DELETE = "security/ddos/protectionProfile/%s"
    ROUTE_LABELS = "routeLabels"
    ROUTE_LABELS_NEXTID = "routeLabels/nextId"
    ROUTE_LABELS_STATUS = "routeLabels/state?nePk=%s"
    FLOWSRESET = "flowsReset"
    STATIC_ROUTE_VRF = "subnets3/configured/vrfs/0"
    TRANSCEIVER = "xcvr/state/%s"
    DDOS = "security/ddos/protectionProfile"
    DDOS_DELETE = "security/ddos/protectionProfile/%s"
    BRIDGE_GROUP = "bridgeGroups"
    
    # ==================== Additional API Endpoints ====================
    # Added to support generated EdgeConnect API modules
    
    # Disks
    DISKS_ID = "disks/%s"
    DISK_USAGE = "diskUsage"
    
    # Interface Labels
    INTERFACE_LABELS_TYPE = "interfaceLabels/%s"
    INTERFACE_LABELS_TYPE_LABEL_ID = "interfaceLabels/%s/%s"
    INTERFACE_LABELS_WAN_TYPE = "interfaceLabels/wanType"
    
    # Port Forwarding
    PORT_FORWARDING_GMS = "portForwarding/gms"
    
    # POE (Power over Ethernet)
    POE_CONFIG = "poe/config"
    POE_STATE = "poe/state"
    POE_CONFIG_SYSTEM = "poe/config/system"
    POE_STATE_SYSTEM = "poe/state/system"
    
    # Password Settings
    PASSWORD_SETTINGS = "passwordSettings"
    
    # Dependencies
    DEPENDENCY_ACL_ACL_NAME = "dependency/acl/%s"
    DEPENDENCY_USER_APP_NAME = "dependency/userApp/%s"
    DEPENDENCY_USER_GROUPS_NAME = "dependency/userGroups/%s"
    
    # Internet Database
    INTERNET_DB_GEO_LOCATE_IP = "internetDb/geoLocateIp"
    INTERNET_DB_GEO_LOCATE_IP_IP = "internetDb/geoLocateIp/%s"
    INTERNET_DB_IP_TO_SERVICE_ID = "internetDb/ipToServiceId"
    INTERNET_DB_SERVICE_ID_TO_SAAS_ID_COUNT = "internetDb/serviceIdToSaasId/count"
    INTERNET_DB_SERVICE_ID_TO_SAAS_ID_COUNTRIES = "internetDb/serviceIdToSaasId/countries"
    INTERNET_DB_SERVICE_ID_TO_SAAS_ID_SAAS_ORGS = "internetDb/serviceIdToSaasId/saasOrgs"
    INTERNET_DB_SERVICE_ID_TO_SAAS_ID_SUB_ATTRIBUTES_TEMPLATE = "internetDb/serviceIdToSaasId/subAttributesTemplate"
    INTERNET_DB_IP_INTELLIGENCE_CLASSIFICATION_DETAIL = "internetDb/ipIntelligenceClassification/detail"
    INTERNET_DB_IP_INTELLIGENCE_CLASSIFICATION_LAST_UPDATE_TIME = "internetDb/ipIntelligenceClassification/lastUpdateTime"
    
    # VTI (Virtual Tunnel Interface)
    VIRTUALIF_VTIS_ADD_MULTIPLE = "virtualif/vtis/addMultiple"
    VIRTUALIF_VTIS_DELETE_MULTIPLE = "virtualif/vtis/deleteMultiple"
    VIRTUALIF_LOOPBACK_LOOPBACK_NAME = "virtualif/loopback/%s"
    VIRTUALIF_LINK_BONDING_STATE_IFNAME = "virtualif/linkBonding/state/%s"
    
    # PKI (Public Key Infrastructure)
    END_ENTITY_PROFILES = "endEntityProfiles"
    EST_SERVER_PROFILE = "estServerProfile"
    EST_SERVER_PROFILES = "estServerProfiles"
    EST_SERVER_PROFILE_NAME = "estServerProfile/%s"
    END_ENTITY_PROFILE_CSR_LABEL = "endEntityProfile/csr/%s"
    END_ENTITY_PROFILE_CERTIFICATE_LABEL = "endEntityProfile/certificate/%s"
    END_ENTITY_PROFILE_LABEL = "endEntityProfile/%s"
    END_ENTITY_PROFILE_UPLOAD_END_ENTITY_CERT = "endEntityProfile/upload/endEntityCert"
    GLOBAL_END_ENTITY_PROFILES = "globalEndEntityProfiles"
    GLOBAL_END_ENTITY_PROFILES_DELETE_MULTIPLE = "globalEndEntityProfiles/deleteMultiple"
    
    # System Info
    POWER_SUPPLY = "powerSupply"
    MEMORY = "memory"
    NETWORK_MEMORY = "networkMemory"
    HELLO = "hello"
    LAST_REBOOT_INFORMATION = "lastRebootInformation"
    PROXY_INFO = "proxyInfo"
    SYSTEM_ATTRIBUTE = "system/%s"
    
    # SSE/Connector
    SSE_CONNECTOR = "sse/connector"
    SSE_CONNECTOR_STATUS = "sse/connector/status"
    SSE_INTERFACE = "sse/interface"
    
    # IP Objects
    IP_OBJECTS_ADDRESS_GROUP = "ipObjects/addressGroup"
    IP_OBJECTS_SERVICE_GROUP = "ipObjects/serviceGroup"
    
    # IP Allow List
    IS_REMOTE_IP_ALLOWED = "isRemoteIpAllowed"
    IP_ALLOW_LIST = "ipAllowList"
    IP_PROTOCOL_NUMBERS = "ipProtocolNumbers"
    
    # User Apps
    USER_APPS_PRIORITY = "userApps/%s"
    USER_APP_GROUPS_GROUP_NAME = "userAppGroups/%s"
    
    # SSL CA Certs
    CA_BUNDLE = "caBundle"
    SSL_CA_CERTS_PUSH = "sslCACertsPush"
    SSL_CERTS_PUSH = "sslCertsPush"
    SSL_CERT_DATA = "sslCertData"
    SSL_SUBSTITUTE_CERTS_PUSH = "sslSubstituteCertsPush"
    SSL_SUBSTITUTE_CERT_BUILTINCERT_GENERATION = "sslSubstituteCert/builtincert/generation"
    
    # Flows
    FLOW_BANDWIDTH_STATS = "flowBandwidthStats"
    
    # Neighbors  
    NEIGHBORS = "neighbors"
    
    # Built-in Policies
    SA_MAP = "saMap"
    HA_MAP_CONFIG = "haMap/config"
    HA_MAP_DELETE_MULTIPLE = "haMap/deleteMultiple"
    
    # GLCP/HPE Service
    HPE_SERVICE_ENABLE = "hpe/service/enable"
    HPE_SERVICE_CONFIG = "hpe/service/config"
    HPE_SERVICE_STATUS = "hpe/service/status"
    
    # Upload
    UPLOAD_FILE = "uploadFile"
    
    # Route Policy
    ROUTE_MAP_DEPENDENCIES_NAME = "routeMap/dependencies/%s"
    ROUTE_MAPS_MAP_NAME = "routeMaps/%s"
    REDIST_ROUTE_MAPS = "redistributionMaps"
    REDISTRIBUTION_MAPS = "redistributionMaps"
    
    # Sys Limits
    SYS_LIMITS = "sysLimits"
    SYS_LIMITS_ATTRIBUTE = "sysLimits/%s"
    
    # LTE
    LTE_CONFIG = "lte/config"
    LTE_STATE = "lte/state"
    LTE_DETAIL_DATA = "lte/detailData"
    
    # Interfaces
    INTERFACES_ATTRIBUTE = "interfaces/%s"
    INTERFACES_DEPLOYMENT = "deployment"
    
    # Roles & Users
    ROLES = "roles"
    USERS_SESSIONS_DELETE = "users/sessions/delete"
    USER_PROFILE_OPTIONS = "userProfile/options"
    
    # Software Upgrade
    INSTALL = "install"
    INSTALL_CANCEL = "install/cancel"
    SWITCH_PARTITION_PARTITION_ID = "switchPartition/%s"
    UPGRADE_SOFTWARE = "upgradeSoftware"
    
    # IPSEC UDP
    SYSTEM_IPSEC_UDP_PORTS = "system/ipsecUdpPorts"
    
    # Multicast
    MULTICAST_CONFIG_ALL = "multicast/config/all"
    
    # OSPF State
    OSPF_CONFIG_ALL_VRFS_INTERFACES = "ospf/config/allVrfs/interfaces"
    OSPF_CONFIG_ALL_VRFS_SYSTEM = "ospf/config/allVrfs/system"
    OSPF_STATE_ALL_VRFS_INTERFACES = "ospf/state/allVrfs/interfaces"
    OSPF_STATE_ALL_VRFS_NEIGHBORS = "ospf/state/allVrfs/neighbors"
    OSPF_STATE_ALL_VRFS_SYSTEM = "ospf/state/allVrfs/system"
    OSPF_STATE_INTERFACES = "ospf/state/interfaces"
    OSPF_STATE_NEIGHBORS = "ospf/state/neighbors"
    OSPF_STATE_SYSTEM = "ospf/state/system"
    OSPF_STATE_VRFS_VRF_ID_INTERFACES = "ospf/state/vrfs/%s/interfaces"
    OSPF_STATE_VRFS_VRF_ID_SYSTEM = "ospf/state/vrfs/%s/system"
    
    # NAT
    NAT_MAPS_MAP_NAME = "natMaps/%s"
    NAT_MAPS_DELETE_MULTIPLE = "natMaps/deleteMultiple"
    
    # Security & Web Services
    SECURE_WEB_SERVICES_CONFIG = "secureWebServicesConfig"
    SECURITY_MAPS_MAP_NAME = "securityMaps/%s"
    SECURITY_MAPS_MAP_NAME_ZONE_MAP_PRIORITY = "securityMaps/%s/%s/%s"
    SECURITY_MAPS_SETTINGS_MAP_NAME = "securityMapsSettings/%s"
    SECURITY_DDOS_IP_REPUTATION = "security/ddos/ipReputation"
    SECURITY_DDOS_IP_REPUTATION_STATUS_SEGMENT_IP_ADDRESS = "security/ddos/ipReputationStatus/%s/%s"
    SECURITY_DDOS_THRESHOLD_STATUS = "security/ddos/thresholdStatus"
    SECURITY_DDOS_THRESHOLD_STATUS_ZONE_ID = "security/ddos/thresholdStatus/%s"
    SESSION_AFFINITY_CONFIG = "sessionAffinityConfig"
    
    # Zones
    ZONES_ZONE_ID = "zones/%s"
    ZONES_CONFIG_EEENABLE = "zones/config/eeenable"
    
    # VRF
    VRF_CONFIG_ENABLE = "vrf/config/enable"
    VRF_CONFIG_SEGMENTS_ID = "vrf/config/segments/%s"
    VRF_CONFIG_MAPS_SRC_VRF = "vrf/config/maps/%s"
    VRF_CONFIG_MAPS_SRC_VRF_RULE_ID = "vrf/config/maps/%s/%s"
    VRF_CONFIG_MAPS_DELETE_MULTIPLE = "vrf/config/maps/deleteMultiple"
    VRF_ZONES_MAP = "vrfZonesMap"
    
    # Overlays
    OVERLAYS3_CONFIG_OVERLAY_ID = "overlays3/config/%s"
    OVERLAYS3_CONFIG_DELETE_MULTIPLE = "overlays3/configDeleteMultiple"
    
    # DHCP
    DHCPD_CONFIG = "dhcpd/config"
    DHCPD_SERVICE = "dhcpd/service"
    DHCPD_STATE_FAILOVER = "dhcpd/state/failover"
    DHCPD_PROFILER = "dhcpd/profiler"
    DHCPD_UTILIZATION_THRESHOLD = "dhcpd/utilizationThreshold"
    
    # BGP Extended
    BGP_CONFIG_NEIGHBOR_ADD_MULTIPLE = "bgp/config/neighbor/addMultiple"
    BGP_CONFIG_NEIGHBOR_DELETE_MULTIPLE = "bgp/config/neighbor/deleteMultiple"
    BGP_CONFIG_VRFS_ALL_NEIGHBOR = "bgp/config/vrfs/all/neighbor"
    BGP_CONFIG_VRFS_ALL_SYSTEM = "bgp/config/vrfs/all/system"
    BGP_CONFIG_VRFS_VRF_ID_NEIGHBOR_IP = "bgp/config/vrfs/%s/neighbor/%s"
    
    # BFD (Bidirectional Forwarding Detection)
    BFD_CONFIG_VRFS = "bfd/config/vrfs"
    
    # VRRP
    VRRP_TEMPLATE = "vrrp/template"
    
    # Tunnels Extended
    TUNNELS_IPSEC_KEY = "tunnelsIpsecKey"
    APPLY_TUNNEL_TEMPLATE = "applyTunnelTemplate"
    PASS_THROUGH_TUNNEL_SOURCE_ENDPOINTS = "passThroughTunnelSourceEndpoints"
    LIVE_VIEW_INFO_ID = "liveViewInfo/%s"
    
    # Bonded Tunnels Extended
    BONDED_TUNNELS_ALIASES = "bondedTunnels/aliases"
    BONDED_TUNNELS_ALL_I_DS = "bondedTunnels/allIDs"
    BONDED_TUNNELS_GET_MULTIPLE = "bondedTunnels/getMultiple"
    BONDED_TUNNELS_GET_STATE_MULTIPLE = "bondedTunnels/getStateMultiple"
    BONDED_TUNNELS_STATE = "bondedTunnels/state"
    
    # Third Party Tunnels Extended
    THIRD_PARTY_TUNNELS_CONFIG_ID = "thirdPartyTunnels/config/%s"
    THIRD_PARTY_TUNNELS_GET_STATE_MULTIPLE = "thirdPartyTunnels/getStateMultiple"
    
    # Optimization & QoS
    OPTIMIZATION_MAPS_MAP_NAME = "optimizationMaps/%s"
    OPTIMIZATION_MAPS_DEFAULT_RULES = "optimizationMaps/defaultRules"
    QOS_MAPS_MAP_NAME = "qosMaps/%s"
    QOS_MAPS_DEFAULT_RULES = "qosMaps/defaultRules"
    QOS_MAPS_DELETE_MULTIPLE = "qosMaps/deleteMultiple"
    
    # Shapers
    SHAPERS_ID = "shapers/%s"
    INBOUND_SHAPERS_ID = "inboundShapers/%s"
    
    # Peers
    PEERS_SP_PEERS = "peers/spPeers"
    
    # Routes
    ROUTES_PREFERRED_ROUTE = "routes/preferredRoute"
    
    # Subnets
    SUBNETS3_ALL_VRFS = "subnets3/all/vrfs"
    SUBNETS3_CONFIGURED_DELETE_MULTIPLE = "subnets3/configured/deleteMultiple"
    
    # Alarms
    ALARM_ACKNOWLEDGEMENT = "alarm/acknowledgement"
    ALARM_SUB_ALARMS = "alarm/subAlarms"
    ALARM_ALL_ECOS_ALARMS = "alarm/allECOSAlarms"
    ALARM_DELETE = "alarm/delete"
    ALARM_NOTE = "alarm/note"
    ALARM_AGGREGATION_SETTINGS = "alarm/aggregationSettings"
    
    # CNProcess
    CNPROCESS_STATE = "cnprocess/state"
    CNPROCESS_NODE = "cnprocess/node"
    CNPROCESS_RESTART_NAME = "cnprocess/restart/%s"
    
    # Debug Files
    DEBUG_FILES_DEBUG_DUMP_GENERATE = "debugFiles/debugDump/generate"
    DEBUG_FILES_DEBUG_DUMP_STATUS = "debugFiles/debugDump/status"
    DEBUG_FILES_DELETE = "debugFiles/delete"
    DEBUG_FILES_DOWNLOAD_FILE = "debugFiles/downloadFile"
    DEBUG_FILES_ZIP_FILES = "debugFiles/zipFiles"
    DEBUG_FILES_ZIP_STATUS = "debugFiles/zipStatus"
    DEBUG_FILES_CANCEL_ZIP_FILES = "debugFiles/cancelZipFiles"
    DEBUG_GENERIC_TYPE = "debug/%s"
    
    # ConfigDB
    CONFIGDB_BACKUP = "configdb/backup"
    CONFIGDB_DB_NAME = "configdb/%s"
    CONFIGDB_DOWNLOAD_DB_NAME = "configdb/download/%s"
    CONFIGDB_RESTORE = "configdb/restore"
    CONFIGDB_UPLOAD = "configdb/upload"
    
    # Events
    CONFIG_EVENTS = "configEvents"
    EVENT_NOTIFY = "eventNotify"
    LAST_EVENT = "lastEvent"
    REGISTERED_EVENTS = "registeredEvents"
    STATE_EVENTS = "stateEvents"
    
    # CLI
    CLI = "cli"
    CLI_MULTIPLE = "cliMultiple"
    CLI_CONFIG_FOR_DB_ASYNC_GENERATE = "cliConfigForDB/async/generate"
    CLI_CONFIG_FOR_DB_ASYNC_RESULT_HANDLE_ID = "cliConfigForDB/async/result/%s"
    CLI_CONFIG_FOR_DB_ASYNC_STATUS_HANDLE_ID = "cliConfigForDB/async/status/%s"
    
    # TCPDUMP
    TCPDUMP_DOWNLOAD = "tcpdump/download"
    TCPDUMP_PROGRESS = "tcpdump/progress"
    TCPDUMP_INTERFACES = "tcpdump/interfaces"
    TCPDUMP_RUN = "tcpdump/run"
    TCPDUMP_STATUS = "tcpdump/status"
    TCPDUMP_STOP = "tcpdump/stop"
    
    # Link Integrity
    LINK_INTEGRITY_TEST_INTERFACE_PATH = "linkIntegrityTest/interface/%s"
    LINK_INTEGRITY_TEST_RUN = "linkIntegrityTest/run"
    LINK_INTEGRITY_TEST_STATUS = "linkIntegrityTest/status"
    LINK_INTEGRITY_TEST_STOP = "linkIntegrityTest/stop"
    
    # License
    LICENSE_IS_REBOOT_REQUIRED = "license/isRebootRequired"
    LICENSE_TOKEN = "license/token"
    LICENSE_VALIDATION = "license/validation"
    
    # SP Portal
    SP_PORTAL_LICENSE_SUMMARY = "spPortal/license/summary"
    
    # Net Flow
    STATS_CONFIG = "statsConfig"
    STATS_AGGREGATE_APPLIANCE = "stats/aggregate/appliance"
    STATS_AGGREGATE_APPLICATION = "stats/aggregate/application"
    STATS_INTERFACES = "stats/interfaces"
    STATS_MINUTE_RANGE = "stats/minuteRange"
    STATS_MINUTE_STATS_FILE = "stats/minuteStats/%s"
    
    # GMS
    GMS_GMS_IP = "gms/%s"
    
    # Speed Test
    SPEED_TEST_START = "speedTest/start"
    SPEED_TEST_STOP = "speedTest/stop"
    SPEED_TEST_CONFIG = "speedTest/config"
    SPEED_TEST_RESULTS_TEST_ID = "speedTest/results/%s"
    
    # Log Viewer
    LOG_VIEWER_DATE_RANGE_LOG_TYPE = "logViewer/dateRange/%s"
    LOG_VIEWER_LOG_TYPE_DATE_LINES = "logViewer/%s/%s/%s"
    
    # Ping Trace
    PING_TRACE = "pingTrace"
    PING_TRACE_PID = "pingTrace/%s"
    
    # NSLookup
    NSLOOKUP_CACHE = "nslookup/cache"
    NSLOOKUP_FQDN = "nslookup/%s"
    NSLOOKUP_FQDN_INTERFACE_NAME = "nslookup/%s/%s"
    
    # Regions
    REGIONS = "regions"
    REGIONS_CONFIG = "regions/config"
    
    # NAC (Network Access Control)
    NACD_STATUS_DISCONNECT = "nacd_status/disconnect"
    NACD_STATUS_HISTORY = "nacd_status/history"
    NACD_STATUS_HISTORY_MAC_DETAIL = "nacd_status/history/%s/detail"
    NACD_STATUS_CACHED = "nacd_status/cached"
    NACD_STATUS_DENY = "nacd_status/deny"
    NACD_STATUS_UNBLOCK = "nacd_status/unblock"
    
    # WCCP
    WCCP_CONFIG_GROUP_GROUP_ID = "wccp/config/group/%s"
    WCCP_CONFIG_SYSTEM = "wccp/config/system"
    WCCP_STATE = "wccp/state"
    
    # TCA (Tunnel Capacity Adjustment)
    TCA_SYSTEM_ID = "tca/system/%s"
    TCA_TUNNEL_TUNNEL_ID = "tca/tunnel/%s"
    
    # TCP/UDP Ports
    TCP_UDP_PORTS = "tcpUdpPorts"
    TOP_SITES = "topSites"
    
    # Application Classification
    APPLICATION_NAMES = "applicationNames"
    APPLICATION_TAGS_INFO = "applicationTags/info"
    APPLICATIONS_INFO = "applications/info"
    COMPOUND_CLASSIFICATION = "compoundClassification"
    COMPOUND_CLASSIFICATION_INFO = "compoundClassification/info"
    DNS_CLASSIFICATION_INFO = "dnsClassification/info"
    METER_FLOW_CLASSIFICATION_INFO = "meterFlowClassification/info"
    PORT_PROTOCOL_CLASSIFICATION_INFO = "portProtocolClassification/info"
    SAAS_CLASSIFICATION_INFO = "saasClassification/info"
    
    # URL Download
    URL_DOWNLOAD = "urlDownload"
    URL_DOWNLOAD_START = "urlDownload/start"
    URL_DOWNLOAD_ID = "urlDownload/%s"
    
    # IPSLA
    IPSLA_CONFIG_MANAGERS_MANAGER_NAME = "ipsla/config/managers/%s"
    
    # Login/Logout
    LOGIN = "login"
    LOGIN_STATUS = "loginStatus"
    LOGOUT = "logout"
    
    # Authentication
    RADIUS = "radius"
    TACACS = "tacacs"
    BYPASS = "bypass"
    
    # Bridge Groups
    BRIDGE_GROUPS_STATE_IFNAME = "bridgeGroups/state/%s"
    
    # Air Gap
    AIR_GAP_ENABLE = "airGap/enable"
    
    # Cipher Settings
    CIPHER_SETTINGS = "cipherSettings"
    
    # Custom Appliance Tags
    CUSTOM_APPLIANCE_TAGS = "customApplianceTags"
    
    # Custom CA Certificates
    CUSTOM_CA_CERT_CERTS = "customCaCert/certs"
    CUSTOM_CA_CERT_CERTS_ALIAS = "customCaCert/certs/%s"
    CUSTOM_CA_CERT_CONNECTIVITY = "customCaCert/connectivity"
    CUSTOM_CA_CERT_ENABLE = "customCaCert/enable"
    
    # Cached Role
    CACHED_ROLE = "cachedRole"
    
    # Backtrace
    BACKTRACE = "backtrace"
    
    # IDS/IPS
    IDSIPS_STATE = "idsips/state"
    IDSIPS_SIGNATURE = "idsips/signature"
    
    # Ikeless
    IKELESS_SEED2 = "ikelessSeed2"
    IKELESS_SEED_ACTIVATE = "ikelessSeed/activate"
    
    # ORO (Orchestrated Routing Overlay)
    ORO_ORO_SPEC = "oro/oroSpec"
    ORO_CHECKSUM = "oro/checksum"
    ORO_DEBUG_GRPC_LINK_STATE = "oro/debug/grpcLinkState"
    ORO_DEBUG_CLOSE_GRPC_CONNECTION = "oro/debug/closeGrpcConnection"
    ORO_GRACEFUL_RESTART = "oro/gracefulRestart"
    
    # OTO (Orchestrated Tunnel Overlay)
    OTO_SPEC = "otoSpec"
    OTO_REMOVE_ALL = "oto/removeAll"
    
    # File Operations
    FILE = "file"
    THIRD_PARTY_LICENSES = "thirdPartyLicenses"
    
    # Swagger Docs
    SWAGGER_DOCS_CONFIG = "swaggerDocsConfig"
    
    # CPU
    CPUSTAT = "cpustat"
    
    # App Express
    APP_EXPRESS_GROUP_STATE = "appExpressGroup/state"
    
    # Admin Distance
    ADMIN_DISTANCE = "adminDistance"
    
    # SNMP
    SNMP_IF_INDEX = "snmp/ifIndex"
    
    # Cloud Applications (SaaS Optimization)
    CLOUD_APPLICATIONS_LICENSE = "cloudApplications/license"


def applianceRestDelete(tail_url, other_app = 'no'):
    if other_app == 'no':
        sp = ApMgmGlobals.getAppliance()
    else:
        sp = ApMgmGlobals.getOtherAppliance()
    return __applianceRestDelete(tail_url, sp)


def __applianceRestDelete(tail_url, sp):
    ipaddr = sp['mgmt_addr']
    cookie = getApplianceRestSession(sp)
    url = 'https://'+ipaddr+'/rest/json/' + tail_url
    logger.info("Delete from Appliance Rest. URL:%s. Cookie:%s." % (url, cookie))
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    if 'edgeosCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'edgeosCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
    request.get_method = lambda: 'DELETE'

    try:
        response = urllib.request.urlopen(request)
    except urllib.error.HTTPError as e:
        target_info = f"Appliance '{sp.get('name', 'Unknown')}' (IP: {sp.get('mgmt_addr', 'Unknown')})"
        raise EnhancedHTTPException(e, method="DELETE", target=target_info, payload=None)

    closeApplianceSession(sp, cookie)
    #return response
    resp = response.read().decode()
    try:
        json_resp = json.loads(resp)
        return json_resp
    except:
        return resp

def applianceRestDeleteByIndex(tail_url, index):
    sp = ApMgmGlobals.getApplianceByIndex(index)
    return __applianceRestDelete(tail_url, sp)

def applianceRestDeleteBySp(tail_url, sp):
    return __applianceRestDelete(tail_url, sp)

    
def appliancePost(tail_url, data, other_app = 'no'):
    if other_app == 'no':
        sp = ApMgmGlobals.getAppliance()
    else:
        sp = ApMgmGlobals.getOtherAppliance()
    return __appliancePost(tail_url, data, sp)
    
def __appliancePost(tail_url, data, sp,timeout=120):
    ipaddr = sp['mgmt_addr']
    cookie = getApplianceRestSession(sp)
    url = 'https://'+ipaddr+'/rest/json/' + tail_url
    data = json.dumps(data).encode("utf-8")
    logger.info("Post data to Appliance Rest. URL:%s. Cookie:%s." % (url, cookie))
    request = urllib.request.Request(url, data, {'Content-Type' : 'application/json'})
    request.add_header('Cookie', cookie)
    if 'edgeosCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'edgeosCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')

    try:
        response = urllib.request.urlopen(request,timeout=timeout)
    except urllib.error.HTTPError as e:
        target_info = f"Appliance '{sp.get('name', 'Unknown')}' (IP: {sp.get('mgmt_addr', 'Unknown')})"
        raise EnhancedHTTPException(e, method="POST", target=target_info, payload=data)

    resp = response.read().decode()
    closeApplianceSession(sp, cookie)
    try:
        json_resp = json.loads(resp)
        return json_resp
    except:
        return resp
    
def appliancePostByIndex(tail_url, data, index):
    sp = ApMgmGlobals.getApplianceByIndex(index)
    return __appliancePost(tail_url, data, sp)

def appliancePostBySp(tail_url, data, sp):
    return __appliancePost(tail_url, data, sp)

    
def applianceGet(tail_url, other_app = 'no'):
    if other_app == 'no':
        sp = ApMgmGlobals.getAppliance()
    else:
        sp = ApMgmGlobals.getOtherAppliance()
    return __applianceGet(tail_url,sp)
    
def __applianceGet(tail_url,sp):
    cookie = getApplianceRestSession(sp)
    ipaddr = sp['mgmt_addr']
    url = 'https://'+ipaddr+'/rest/json/' + tail_url
    logger.info("Get data from Appliance Rest. URL:%s. Cookie:%s." % (url, cookie))
    request = urllib.request.Request(url)
    request.add_header('Cookie', cookie)
    if 'edgeosCsrfToken' in cookie:
        x_xsrf_token = re.findall(r'edgeosCsrfToken=(.*?);', cookie)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')

    try:
        response = urllib.request.urlopen(request)
    except urllib.error.HTTPError as e:
        target_info = f"Appliance '{sp.get('name', 'Unknown')}' (IP: {sp.get('mgmt_addr', 'Unknown')})"
        raise EnhancedHTTPException(e, method="GET", target=target_info, payload=None)

    closeApplianceSession(sp, cookie)
    json_resp = json.loads(response.read().decode())
    return json_resp
    
def applianceGetByIndex(tail_url, index):
    sp = ApMgmGlobals.getApplianceByIndex(index)
    return __applianceGet(tail_url,sp)

def applianceGetBySp(tail_url, sp):
    return __applianceGet(tail_url,sp)

def getApplianceRestSession(sp):
    url = 'https://' + sp['mgmt_addr'] + '/rest/json/login'
    data = json.dumps({"user": sp['login'], "password": sp['password']}).encode("utf-8")
    request = urllib.request.Request(url, data, {'Content-Type':'application/json'})
    response = urllib.request.urlopen(request)
    # cookie = response.info().dict['set-cookie']
    cookie = ""
    for item in response.headers.items():
        if "Set-Cookie" in item:
            cookie = cookie + "," + item[1]
    if 'edgeosCsrfToken' in cookie:
        edgeos_csrf_token = re.findall(r'edgeosCsrfToken=.*?;', cookie)[0]
        vxoa_session_id = re.findall(r'(vxoaSessionID=.*?);', cookie)[0]
        cookie = edgeos_csrf_token + vxoa_session_id
    return cookie
    
def closeApplianceSession(sp, token):
    url = 'https://' + sp['mgmt_addr'] + '/rest/json/logout'
    request = urllib.request.Request(url)
    request.add_header('Cookie', token)
    if 'edgeosCsrfToken' in token:
        x_xsrf_token = re.findall(r'edgeosCsrfToken=(.*?);', token)[0]
        request.add_header('X-XSRF-Token', x_xsrf_token)
        request.add_header('Content-Type', 'application/json; charset=utf-8')
    response = urllib.request.urlopen(request)

def restRaiseAppAlarm(alarm='262157', other_app='no'):
    """
    Alarm ID:
    '262157': Major,Clearable. '262158': Warning,Clearable. '262166':Critical,Non-clearable
    """
    data = {'action' : '/cn/alarms/actions/raise_alarm', 
            'args'   : [
                        {'name' : 'param_1', 'value' : 'foo1', 'type' : 'string'}, 
                        {'name' : 'alarm_type', 'value' : alarm, 'type' : 'uint32'}, 
                        {'name' : 'param_2', 'value' : 'foo2', 'type' : 'string'}, 
                        {'name' : 'param_3', 'value' : 'alarm for testing', 'type' : 'string'}, 
                        {'name' : 'comment', 'value' : 'comment', 'type' : 'string'}, 
                        ]}
    appliancePost(RestURL.ACTION, data, other_app)

def restClearAppAlarm(alarm='262157', other_app='no'):
    data = {'action' : '/cn/alarms/actions/clear_alarm', 
            'args'   : [
                        {'name' : 'param_1', 'value' : 'foo1', 'type' : 'string'}, 
                        {'name' : 'alarm_type', 'value' : alarm, 'type' : 'uint32'}, 
                        {'name' : 'param_2', 'value' : 'foo2', 'type' : 'string'}, 
                        {'name' : 'param_3', 'value' : 'alarm for testing', 'type' : 'string'}, 
                        {'name' : 'comment', 'value' : 'comment', 'type' : 'string'}, 
                        ]}
    appliancePost(RestURL.ACTION, data, other_app)

def getShaperByRestURL(kbps=True, other_app='no', direction='outbound'):
    """
    Get Wan Max Bandwidth and Traffic Classes by Rest URL.
    kbps: True, Min/Max Bandwidth returned with 'kbps' as unit
          False, Min/Max Bandwidth returned with 'mbps' as unit
    """
    if direction == 'outbound':
        shp_url = RestURL.SHAPERS
    else:
        shp_url = RestURL.SHAPERS_INBOUND
    rest_data = applianceGet(shp_url, other_app)
    results = {}
    for interface in list(rest_data.keys()):
        results[interface] = {}
        if 'traffic-class' not in list(rest_data[interface].keys()):continue
        results[interface]['max_bw'] = rest_data['wan']['max_bw'] if interface=='default' else rest_data[interface]['max_bw']
        results[interface]['accuracy'] = rest_data[interface]['accuracy']
        results[interface]['dyn_bw_enable'] = rest_data[interface]['dyn_bw_enable']
        results[interface]['enable'] = rest_data[interface]['enable']
        results[interface]['dyn_bw_enable'] = rest_data[interface]['dyn_bw_enable']
        results[interface]['traffic-class'] = []
        for id in list(rest_data[interface]['traffic-class'].keys()):
            d = rest_data[interface]['traffic-class'][id]
            hdr = ['name', 'priority', 'min_bw', 'min_bw_abs', 'excess', 'max_bw', 'max_bw_abs', 'max_wait', 'flow_limit']
            temp = [str(d[x]) if x not in ['min_bw_abs', 'max_bw_abs', 'flow_limit'] else '{:,}'.format(d[x]) for x in hdr]
            temp.insert(0, id)
            temp_if = 'wan' if interface == 'default' else interface
            min_bw_abs = temp.pop(4)
            temp.insert(4, min_bw_abs if kbps else "%.2f" % (float(min_bw_abs)))
            min_bw_act = round(float(d['min_bw']*rest_data[temp_if]['max_bw'])/100)
            min_bw_act = min_bw_act if min_bw_act > d['min_bw_abs'] else d['min_bw_abs']
            if min_bw_act > results[interface]['max_bw']:
                min_bw_act = results[interface]['max_bw']
            min_bw_act = "%.0f" % min_bw_act
            temp.insert(5, "{:,}".format(int(min_bw_act)) if kbps else "%.2f" % (float(min_bw_act)/1000))
            max_bw_abs = temp.pop(8)
            abs = str("%.2f" % (float(max_bw_abs.replace(",", "")) / 1000)).split(".")
            temp.insert(8, max_bw_abs if kbps else "{:,}".format(int(abs[0])) + "." + abs[1])
            max_bw_act = round(float(d['max_bw']*rest_data[temp_if]['max_bw'])/100)
            max_bw_act = max_bw_act if max_bw_act < d['max_bw_abs'] else d['max_bw_abs']
            max_bw_act = "%.0f" % max_bw_act
            temp.insert(9, "{:,}".format(int(max_bw_act)) if kbps else "%.2f" % (float(max_bw_act)/1000))
            results[interface]['traffic-class'].append(temp)
    return results

def getPassThroughMaxBWByRestURL(other_app='no'):
    """
    Get Pass-Through traffic Max Bandwidth by Rest URL.
    """
    return applianceGet(RestURL.TUNNELS, other_app)['pass-through']['max_bw']
    
def getShaperDefaultValueByRestURL(other_app = 'no'):
    """
    Get the default value by access url like this "http://<redacted-ip>/rest/json/shapers/default", <redacted-ip> is the ip address of appliance.
    The return value is a list like this: [[name_value, priority_value, min_bw_value, excess_value, max_wait_value]...]
    """
    default_dict = applianceGet('shapers/default', other_app)
    default_list = []
    value_name = ['name', 'priority', 'min_bw', 'excess', 'max_wait']
    for i in range(10):
        i += 1
        i = str(i)
        row = []
        for item in value_name:
            row.append(str(default_dict['traffic-class'][i][item]))
        default_list.append(row)
    return default_list

def postDeploymentByRestURL(mode, interfaces, netmask, sp):
    """
    Set deployment mode by Rest URL.
    :param mode: bridge/router/ilrm/server
    :param interfaces: [[[interface1_ip, interface1_vlan, interface1_nexthop], [interface1_sub_ip, None, interface1_sub_nexthop], ...],[[interface2...], [interface2_sub...]], ...]
    :param netmask: 24 for ipv4 address, 64 for ipv6 address
    :param sp: dict of appliance configurations, e.g. ApMgmGlobals.getApplianceByIndex('vxa1')
    """
    cur_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
    set_data = copy.deepcopy(cur_data)
    reboot_temp = {'reboot_type': 'Normal', 'save_db': True, 'clear_nm': False, 'next_partition': False,
                   'empty_db': False, 'empty_db_err': False, 'delay': 0}
    if mode == 'bridge':
        set_data['sysConfig']['mode'] = 'bridge'
        set_data['sysConfig']['useMgmt0'] = False
        set_data['sysConfig']['inline'] = False
        set_data['modeIfs'] = []
        intf_temp = {'devNum': 'bdg1', 'ifName': 'bvi0', 'applianceIPs': []}
        spip_temp = {'wanNexthop': '', 'ip': '', 'mask': int(netmask),
                     'brifs': {'wan0': {}, 'lan0': {}}}
        wan_temp = {'wanSide': True, 'maxBW': {'outbound': 2000}, 'lanSide': False, 'harden': 0, 'behindNAT': 'none', 'label': ''}
        lan_temp = {'harden': 0, 'behindNAT': 'none', 'lanSide': True, 'wanSide': False, 'label': ''}
        for i,interface in enumerate(interfaces):
            intf = copy.deepcopy(intf_temp)
            intf['devNum'] = 'bdg%s' % (i+1)
            intf['ifName'] = 'bvi%s' % i
            for sub_intf in interface:
                ip = sub_intf[0]
                nh = sub_intf[-1]
                spip = copy.deepcopy(spip_temp)
                spip['ip'] = ip
                spip['wanNexthop'] = nh
                if sub_intf[1] != None: spip['vlan'] = sub_intf[1]
                spip['brifs'] = {'wan%s' % i:copy.deepcopy(wan_temp), 'lan%s' % i:copy.deepcopy(lan_temp)}
                intf['applianceIPs'].append(spip)
            set_data['modeIfs'].append(intf)

    # Validate if appliance requires rebooting
    # Add reboot configuration to post data if needed
    reboot_state = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, set_data, sp)
    logger.info("Reboot state: %s." % reboot_state)
    if reboot_state['err'] != None:
        logger.info("Abort the change because error exists. Error: %s." % reboot_state['err'])
        return

    if reboot_state['rebootRequired']: set_data['reboot'] = reboot_temp
    try:
        appliancePostBySp(RestURL.DEPLOYMENT, set_data, sp)
    except urllib.error.URLError:
        logger.info("Appliance is rebooting.")

    if reboot_state['rebootRequired']:
        logger.info("Wait for reboot process initiating. Sleep 60 seconds.")
        time.sleep(60)

    # Wait for appliance is initiated and recovering from rebooting
    for i in range(30):
        try:
            response = applianceGetBySp(RestURL.SYSTEM_INFO, sp)
            logger.info("Uptime: %s." % response['uptimeString'])
            # uptimeString: "3d 2h 5m 39.600s", act_uptime: ['3', '2', '5', '39.600']
            act_uptime = re.findall(r'([0-9.]+)[dhms]?', response['uptimeString'])
            if (len(act_uptime) > 2) or (len(act_uptime) == 2 and int(act_uptime[0]) >= 1): # Uptime exceeds 1 min
                break
        except:
            logger.info("Appliance is not ready, please wait...")
        logger.info("Wait for 20 seconds")
        time.sleep(20)

def rebootApplianceByRest(app_index='a', reboot_data=None):
    """
    #Reboot appliance by index using rest url.
    :param app_index:Character a, b or c.
    :param reboot_data: Default is None, you can give a detail dict.
    :return: None
    """

    if reboot_data == None:
        reboot_data = {"reboot_type": "Normal", "save_db": 'true', "clear_nm": 'false', "next_partition": 'false',
                       "empty_db": 'false', "empty_db_err": 'false', "delay": 0}
        appliancePostByIndex(RestURL.REBOOT, reboot_data, app_index)

def getFlowDataByRest(app_index='a', reclassify=True):
    """
    :param app_index: Last character of appliance.
    :return: a list contains many dicts for every flow.
    """
    if reclassify:
        appliancePostByIndex(RestURL.FLOW_RECLASSIFICATION, {"spIds":[]}, app_index)
        time.sleep(20)
    flows = applianceGetByIndex(RestURL.FLOWS_LAST5, app_index)
    fds = []
    for flow in flows['flows']:
        fd = {'app_name': flow[3], 'protocol': flow[26], 'src_ip': flow[9], 'src_port': flow[10], 'dest_ip': flow[16],
              'dest_port': flow[17], 'inbound_tunnel': flow[28], 'outbound_tunnel': flow[27]}
        fds.append(fd)
    return fds
