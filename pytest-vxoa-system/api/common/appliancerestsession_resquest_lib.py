import urllib.request, urllib.error, urllib.parse
import json
import copy
import time
import re
from api.common.globals import ApMgmGlobals
import logging
logger=logging.getLogger(__name__)
import requests

import ssl
ssl._create_default_https_context = ssl._create_unverified_context

class RestURL(object):
    ACLS = "acls"
    ACLS_ACLNAME = "acls/%s"
    ACTION = "action"
    ADDMULTIPLETUNNELS = "addMultipleTunnels"
    ALARM = "alarm"
    ALARM_DESC = "alarm/description2"
    AUTHENTICATION = "authentication"
    APPLICATION_TAGS = "applicationTags"
    ADMIN_DISTANCE = 'adminDistance'
    APP_DEFINITION_PORT_PROTOCOL_GET = "portProtocolClassification"
    APP_DEFINITION_DOMAIN_NAME_GET = "dnsClassification"
    BANNERS = "banners"
    BGP_CONFIG = "bgp/config/system"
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
    DELETEMULTIPLETUNNELS = "deleteMultipleTunnels"
    DEPLOYMENT = "deployment"
    DEPLOYMENT_VALIDATE = "deployment/validate"
    DISKS = "disks"
    DNS = "resolver"
    DNSCACHE_CONFIG = "dnsCache/config"
    DSCP_STATS = "stats/aggregate/dscp"
    DHCP_LEASES = "dhcpd/leases"
    FLOWS = "flows?filter=all&uptime=anytime"
    FLOWS_LAST5 = "flows?filter=all&uptime=last5m&&&&&&&&&&"
    FLOWS_S1 = "flows?filter=all&uptime=anytime&bytes=total&application=&traffic=all&ip1=%s&ip2=%s&port1=&port2=&protocol=&vlan=&tunnelNameList=&maxFlows=7000"
    FLOWS_S2 = "flows?filter=all&uptime=term5m&port1=%s&&&&&&&&"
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
    NAT_ALL = "natAll"
    NAT_MAPS = "natMaps"
    NAT_PRIORITY="nat/maps/%s/prio/%s"
    NAT_POOL="nat/natPools/%s"
    NAT_POOL_POST="nat/natPools"
    NAT_SET_MAPS = "nat/maps"
    NETFLOW = "netFlow"
    NETFLOWSTAT = "netFlowStat"
    NETWORK_INTERFACES = "networkInterfaces"
    NETWORK_ROUTES = "networkRoutes"
    NEXTHOP = "nexthops"
    NEXTHOPTUNNELS_CONFIG="nextHopTunnels/config"
    OPTIMIZATION_MAPS = "optimizationMaps"
    OPTIMIZATION_MAP_DELETE = "optimizationMaps/deleteMultiple"
    OVERLAYS_CONFIG = "overlays2/config"
    OSPF_CONFIG_SYSTEM = "ospf/config/system"
    OSPF_CONFIG_INTF = "ospf/config/interfaces"
    PEER_PRIORITY = "peerPriorityList/config"
    PEERS = "/peers"
    PPPOE_CONFIG = "virtualif/pppoe/config"
    PPPOE_STATE = "virtualif/pppoe/state"
    PPPOE_DELETE = "virtualif/pppoe/%s"
    QOS_MAPS = "qosMaps"
    REALTIME_STATS = "/stats/realtimeStats"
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
    SUBNETS_STATE_PEERSINFO = "subnets/state/peersInfo"
    SYSTEM = "system"
    SYSTEM_INFO = "systemInfo"
    TCA_SYSTEM = "tca/system"
    TCA_TUNNEL = "tca/tunnel"
    TIME = "time"
    THIRD_PARTY_TUNNELS_ALLIDS="thirdPartyTunnels/allIDs"
    THIRD_PARTY_TUNNELS_ALIASES = "thirdPartyTunnels/aliases"
    THIRD_PARTY_TUNNELS_CONFIG = "thirdPartyTunnels/config"
    THIRD_PARTY_TUNNELS_STATE = "thirdPartyTunnels/state"
    THIRD_PARTY_TUNNELS_DELETE = "thirdPartyTunnels/deleteMultiple"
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
    ZONESGET = "zones"
    REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT = "redistributionMaps?mapType=subshare-out"
    REDISTRIBUTION_MAPTYPE_OSPF_OUT = "redistributionMaps?mapType=ospf-out"
    REDISTRIBUTION_MAPTYPE_BGP_IN = "redistributionMaps?mapType=bgp-inbound"
    REDISTRIBUTION_MAPTYPE_BGP_OUT = "redistributionMaps?mapType=bgp-outbound"
    VRF_SEGMENTS = "vrf/config/segments"
    ALL_ZONES = "zones"
    VRF_SUBNETS3_CONFIGURED = "subnets3/configured/vrfs/%s"
    VRF_INBOUND_PORT_FORWARDING = "portForwarding2"
    THIRDPARTY_TUNNEL_ALIASES = "thirdPartyTunnels/aliases??limit=20000&"
    VRF_OSPF_CONFIG_SYSTEM = "ospf/config/vrfs/%s/system"
    VRF_OSPF_CONFIG_INTF = "ospf/config/vrfs/%s/interfaces"
    VRF_OSPF_CONFIG_AREAS = "/ospf/config/areas?segment=%s"
    VRF_OSPF_NEIGHBOR_STATE = "/ospf/state/vrfs/%s/neighbors"
    VRF_SUBNETS3_ALL = "/subnets3/all/vrfs/%s"
    DSCP_OVERRIDE = "qosMaps/dscpOverride"
    LINK_AGGREGATION = "/virtualif/linkBonding/config"
    INTERFACES_DEPLOYMENT = "interfaces/deployment"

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
    logging.info("Delete from Appliance Rest. URL:%s. Cookie:%s." % (url, cookie))
    session = requests.Session()
    if 'edgeosCsrfToken' in cookie:
        request1 = session.delete(url, headers={'Content-Type': 'application/json',
                                                 'X-XSRF-TOKEN': cookie['edgeosCsrfToken']}, cookies=cookie,timeout=30,verify=False)
    else:
        request1 = session.delete(url, headers={'Content-Type': 'application/json'}, cookies=cookie,verify=False)
    #logger.info(request1.json())
    closeApplianceSession(sp,cookie)
    try:
        json_resp = json.loads(request1.json())
        return json_resp
    except:
        return request1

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
    
def __appliancePost(tail_url, data, sp):
    ipaddr = sp['mgmt_addr']
    cookie = getApplianceRestSession(sp)
    url = 'https://'+ipaddr+'/rest/json/' + tail_url
    data = json.dumps(data)
    logging.info("Post data to Appliance Rest. URL:%s. Cookie:%s." % (url, cookie))
    session = requests.Session()
    if 'edgeosCsrfToken' in cookie:
        request = session.post(url, data, headers={'Content-Type': 'application/json',
                                                        'X-XSRF-TOKEN': cookie['edgeosCsrfToken']},
                                    cookies=cookie, verify=False)
    else:
        request = session.post(url, data, headers={'Content-Type': 'application/json'}, cookies=cookie,
                                    verify=False)
    closeApplianceSession(sp, cookie)
    try:
        json_resp = json.loads(request.json())
        return json_resp
    except:
        return request
    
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
    url = 'https://'+sp['mgmt_addr']+'/rest/json/' + tail_url
    logging.info("Get data from Appliance Rest. URL:%s. Cookie:%s." % (url, cookie))
    session = requests.Session()
    try:
        if 'edgeosCsrfToken' in cookie:
            request1 = session.get(url, headers={'Content-Type': 'application/json',
                                                     'X-XSRF-TOKEN': cookie['edgeosCsrfToken']}, cookies=cookie,verify=False)
        else:
            request1 = session.get(url, headers={'Content-Type': 'application/json'}, cookies=cookie,verify=False)
        logging.info(request1.json())
        return request1.json()
    except requests.exceptions.RequestException as e:
        raise Exception(e)
    closeApplianceSession(sp,cookie)


def applianceGetByIndex(tail_url, index):
    sp = ApMgmGlobals.getApplianceByIndex(index)
    return __applianceGet(tail_url,sp)

def applianceGetBySp(tail_url, sp):
    return __applianceGet(tail_url,sp)

def getApplianceRestSession(sp):
    url = 'https://' + sp['mgmt_addr'] + '/rest/json/login'
    data = json.dumps({"user": sp['login'], "password": sp['password']})
    logging.info("Creating REST API connection to appliance: " + sp['mgmt_addr'] + "\n")
    try:
        session = requests.Session()
        response = session.post(url, data, headers={'Content-Type': 'application/json'}, verify=False)
        cookie = response.cookies.get_dict()
        return cookie
    except Exception as e:
        logging.info(e)

def closeApplianceSession(sp, token):
    url = 'https://' + sp['mgmt_addr'] + '/rest/json/logout'
    session = requests.Session()
    if 'edgeosCsrfToken' in token:
        request = session.get(url, headers={'Content-Type': 'application/json',
                                                 'X-XSRF-TOKEN': token['edgeosCsrfToken']}, cookies=token,
                                   verify=False)
    else:
        request = session.get(url, headers={'Content-Type': 'application/json'}, cookies=token,verify=False)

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
        results[interface]['traffic-class'] = []
        for id in list(rest_data[interface]['traffic-class'].keys()):
            d = rest_data[interface]['traffic-class'][id]
            hdr = ['name', 'priority', 'min_bw', 'min_bw_abs', 'excess', 'max_bw', 'max_bw_abs', 'max_wait', 'flow_limit']
            temp = [str(d[x]) if x not in ['min_bw_abs', 'max_bw_abs', 'flow_limit'] else '{:,}'.format(d[x]) for x in hdr]
            temp.insert(0, id)
            temp_if = 'wan' if interface == 'default' else interface
            min_bw_abs = temp.pop(4)
            temp.insert(4, "{:,}".format(int(min_bw_abs)) if kbps else "%.2f" % (float(min_bw_abs)))
            min_bw = "%.0f" % round(float(d['min_bw']*rest_data[temp_if]['max_bw'])/100)
            temp.insert(5, "{:,}".format(int(min_bw)) if kbps else "%.2f" % (float(min_bw)/1000))
            max_bw_abs = temp.pop(8)
            abs = str("%.2f" % (float(max_bw_abs.replace(",", "")) / 1000)).split(".")
            temp.insert(8, max_bw_abs if kbps else "{:,}".format(int(abs[0])) + "." + abs[1])
            max_bw = "%.0f" % round(float(d['max_bw']*rest_data[temp_if]['max_bw'])/100)
            temp.insert(9, "{:,}".format(int(max_bw)) if kbps else "%.2f" % (float(max_bw)/1000))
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
    logging.info("Reboot state: %s." % reboot_state)
    if reboot_state['err'] != None:
        logging.info("Abort the change because error exists. Error: %s." % reboot_state['err'])
        return

    if reboot_state['rebootRequired']: set_data['reboot'] = reboot_temp
    try:
        appliancePostBySp(RestURL.DEPLOYMENT, set_data, sp)
    except urllib.error.URLError:
        logging.info("Appliance is rebooting.")

    if reboot_state['rebootRequired']:
        logging.info("Wait for reboot process initiating. Sleep 60 seconds.")
        time.sleep(60)

    # Wait for appliance is initiated and recovering from rebooting
    for i in range(30):
        try:
            response = applianceGetBySp(RestURL.SYSTEM_INFO, sp)
            logging.info("Uptime: %s." % response['uptimeString'])
            # uptimeString: "3d 2h 5m 39.600s", act_uptime: ['3', '2', '5', '39.600']
            act_uptime = re.findall(r'([0-9.]+)[dhms]?', response['uptimeString'])
            if (len(act_uptime) > 2) or (len(act_uptime) == 2 and int(act_uptime[0]) >= 1): # Uptime exceeds 1 min
                break
        except:
            logging.info("Appliance is not ready, please wait...")
        logging.info("Wait for 20 seconds")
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
