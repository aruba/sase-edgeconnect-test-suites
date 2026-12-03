import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_dhcp_failover_temp import SystemVxoaDhcpFailoverTemp
from testsuites.system.common.system_helpers import FlowsHelpers

class systemVxoaSecureLoggingTemp(SystemVxoaDhcpFailoverTemp,SystemVxoaVRFTemp, FlowsHelpers,object):
    """
    Steps of this template:


    author: <redacted>
    """
    ECVA_NEPK = None
    ECVC_NEPK = None

    def init(self):
        pass

    def before(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_names = ['a', 'b', 'c', 'd']
        self.sps = []
        for sp in self.sp_names:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond9110 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9110 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9200 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')
        self.beyond9420 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0431')))
        self.gms_beyond_9420 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.4.2')

        self.init()
        self.tg_names = ['tga', 'tgb', 'tgc', 'tgd']
        if self.tg_names:
            self.tgs = createSpecificTgInfos(tgs_name=self.tg_names, params_match_rule='full')

        self.remoteserverIP = self.drive_data['remoteserverIp']
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()
        self.sp1wan0 = self.tb_para["ecva-wan0-ip"]
        self.sp1lan0 = self.tb_para["ecva-lan0-ip"]
        self.sp2wan0 = self.tb_para["ecvb-wan0-ip"]
        self.sp3wan0 = self.tb_para["ecvc-wan0-ip"]
        self.sp4wan0 = self.tb_para["ecvd-wan0-ip"]

        self.tgaeth1 = self.tb_para["tga-eth1"]
        self.wanem1_eth1 = self.tb_para["wanem-eth1"]
        self.wanem1_eth2 = self.tb_para["wanem-eth2"]
        self.prefix = ".0/24"
        self.wanemsessions = createWanemCliSession()
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0387')))
        self.all_segments = self.drive_data['all_segments']
        self.acl_name = "test_Log"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        # Overlay
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False
        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.step.genStep('Push labels')
        #self.gmsrest.pushLabels()

        self.vlan_id = 10
        self.lanInterfaceName = "lan0"
        self.base_vrfs = self.drive_data['base_vrfs']
        self.base_zones = self.drive_data['base_zones']
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.all_zones = self.drive_data['all_zones']
        self.all_segments = self.drive_data['all_segments']
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.all_wan_labels = self.drive_data['all_wan_labels']




    def setupHAWithDHCP(self):
        self.step.genStep("Setup HA with DHCP Server between appliances.")
        ecva_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True, "haIf": "lan1",
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1608')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4,
                                                                         "dhcpd": {"type": "server", "server": {
                                                                             "prefix": (lab_credentials.get('ip_1606') + "/24"),
                                                                             "ipStart": (lab_credentials.get('ip_1610')),
                                                                             "ipEnd": (lab_credentials.get('ip_1616')),
                                                                             "gw": [(lab_credentials.get('ip_1607'))], "dns": [(lab_credentials.get('ip_0385'))],
                                                                             "ntpd": [], "netbios": [],
                                                                             "netbiosNodeType": "B", "maxLease": 3600,
                                                                             "defaultLease": 3600, "options": {},
                                                                             "host": {}, "failover": False},
                                                                                   "relay": {"dhcpserver": [],
                                                                                             "option82": False,
                                                                                             "option82_policy": "append"}}}]},
                                                                   {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1605')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1604')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "1",
                                                                         "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2854')), "mask": 30,
                                                                                      "wanNexthop": (lab_credentials.get('ip_2855')),
                                                                                      "dhcp": False, "lanSide": False,
                                                                                      "wanSide": True, "label": "2",
                                                                                      "harden": 0, "behindNAT": "none",
                                                                                      "maxBW": {"outbound": "4000"},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 100}], "side": "wan"},
                                                                   {"devNum": "rtr4", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2858')), "mask": 30,
                                                                                      "wanNexthop": "", "dhcp": False,
                                                                                      "lanSide": True, "wanSide": False,
                                                                                      "label": "", "harden": 0,
                                                                                      "behindNAT": "none", "maxBW": {},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 101}], "side": "lan"}],
            "dpRoutes": [], "dhcpFailover": {}}
        ecvc_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True, "haIf": "lan1",
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1609')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4,
                                                                         "dhcpd": {"type": "server", "server": {
                                                                             "prefix": (lab_credentials.get('ip_1606') + "/24"),
                                                                             "ipStart": (lab_credentials.get('ip_1610')),
                                                                             "ipEnd": (lab_credentials.get('ip_1616')),
                                                                             "gw": [(lab_credentials.get('ip_1607'))], "dns": [(lab_credentials.get('ip_0385'))],
                                                                             "ntpd": [], "netbios": [],
                                                                             "netbiosNodeType": "B", "maxLease": 3600,
                                                                             "defaultLease": 3600, "options": {},
                                                                             "host": {}, "failover": False},
                                                                                   "relay": {"dhcpserver": [],
                                                                                             "option82": False,
                                                                                             "option82_policy": "append"}}}]},
                                                                   {"devNum": "rtr3", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1623')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1622')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "2",
                                                                         "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr2", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2855')), "mask": 30,
                                                                                      "wanNexthop": "", "dhcp": False,
                                                                                      "lanSide": True, "wanSide": False,
                                                                                      "label": "", "harden": 0,
                                                                                      "behindNAT": "none", "maxBW": {},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 100}], "side": "lan"},
                                                                   {"devNum": "rtr4", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2857')), "mask": 30,
                                                                                      "wanNexthop": (lab_credentials.get('ip_2858')),
                                                                                      "dhcp": False, "lanSide": False,
                                                                                      "wanSide": True, "label": "1",
                                                                                      "harden": 0, "behindNAT": "none",
                                                                                      "maxBW": {"outbound": "4000"},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 101}], "side": "wan"}],
            "dpRoutes": [], "dhcpFailover": {}}
        # ha_data = {"0": {"appliances": [{"nePk": self.ecva_ne, "haIf": "lan1"}, {"nePk": self.ecvc_ne, "haIf": "lan1"}],
        #                  "subnet": self.ha_subnet,"mask": 30,
        #                     "vlanStart": 100}}
        ha_data = {
            "0": {
                "appliances": [
                    {
                        "nePk": self.ecva_ne,
                        "haIf": "lan1",
                        "haSyncInfo": {
                            "haSyncInterface": "lan1.164",
                            "localIP": (lab_credentials.get('ip_2867')),
                            "peerIP": (lab_credentials.get('ip_2866')),
                            "vlanMask": 0
                        }
                    },
                    {
                        "nePk": self.ecvc_ne,
                        "haIf": "lan1",
                        "haSyncInfo": {
                            "haSyncInterface": "lan1.164",
                            "localIP": (lab_credentials.get('ip_2866')),
                            "peerIP": (lab_credentials.get('ip_2867')),
                            "vlanMask": 0
                        }
                    }
                ],
                "subnet": (lab_credentials.get('ip_2853') + "/24"),
                "mask": 30,
                "vlanStart": 100
            }
        }
        for i in range(10):
            try:
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecva_ne, ecva_deployment)
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvc_ne, ecvc_deployment)
                postGmsRestSession(GmsRestURL.HAGROUPS, ha_data)
                break
            except Exception as e:
                self.step.genStep("Failed to apply HA deployment: %s." % e)
                self.step.genStep("Sleep 30 seconds and try again.")
                time.sleep(30)
        if i == 9:
            raise Exception("Failed to apply HA deployment.")
        self.step.genStep("Update different IPSec UDP Ports for appliances.")
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.ecva_ne,
                           {"overlaySettings": {"ipsecUdpPort": "13010", "isUserDefinedIPSecUDPPort": True},
                            "contact": {"name": "", "email": ""},
                            "location": {"address": "", "address2": "", "city": "", "country": "", "state": "",
                                         "zipCode": ""}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.ecvc_ne,
                           {"overlaySettings": {"ipsecUdpPort": "13000", "isUserDefinedIPSecUDPPort": True},
                            "contact": {"name": "", "email": ""},
                            "location": {"address": "", "address2": "", "city": "", "country": "", "state": "",
                                         "zipCode": ""}})
        self.step.genStep("Enable overlay manager.")
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enable'] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_json)

    def restoreDeployment(self):
        self.step.genStep("Remove HA and DHCP configs on appliances.")
        ecva_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1608')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4,
                                                                         "dhcpd": {"type": "none", "server": {
                                                                             "prefix": (lab_credentials.get('ip_1606') + "/24"),
                                                                             "ipStart": (lab_credentials.get('ip_1610')),
                                                                             "ipEnd": (lab_credentials.get('ip_1616')),
                                                                             "gw": [(lab_credentials.get('ip_1607'))], "dns": [(lab_credentials.get('ip_0385'))],
                                                                             "ntpd": [], "netbios": [],
                                                                             "netbiosNodeType": "B", "maxLease": "3600",
                                                                             "defaultLease": "3600", "options": {},
                                                                             "host": {}, "failover": False, "mask": "",
                                                                             "startOffset": "", "endOffset": "",
                                                                             "defGwEnable": False},
                                                                                   "relay": {"dhcpserver": [],
                                                                                             "option82": False,
                                                                                             "option82_policy": "append"}}}]},
                                                                   {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1605')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1604')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "",
                                                                         "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan",
                                                                    "applianceIPs": [{"ip": "", "mask": "", "vlan": "",
                                                                                      "subif": None, "wanNexthop": "",
                                                                                      "wanSide": True, "lanSide": False,
                                                                                      "dhcp": True, "harden": 0,
                                                                                      "behindNAT": "none", "label": "",
                                                                                      "maxBW": {"outbound": "4000"},
                                                                                      "zone": 0, "comment": "",
                                                                                      "version": 4}]}], "dpRoutes": [],
            "dhcpFailover": {}}
        ecvc_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1609')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4,
                                                                         "dhcpd": {"type": "server", "server": {
                                                                             "prefix": (lab_credentials.get('ip_1606') + "/24"),
                                                                             "ipStart": (lab_credentials.get('ip_1610')),
                                                                             "ipEnd": (lab_credentials.get('ip_1616')),
                                                                             "gw": [(lab_credentials.get('ip_1607'))], "dns": [(lab_credentials.get('ip_0385'))],
                                                                             "ntpd": [], "netbios": [],
                                                                             "netbiosNodeType": "B", "maxLease": 3600,
                                                                             "defaultLease": 3600, "options": {},
                                                                             "host": {}, "failover": False},
                                                                                   "relay": {"dhcpserver": [],
                                                                                             "option82": False,
                                                                                             "option82_policy": "append"}}}]},
                                                                   {"devNum": "rtr2", "ifName": "lan2", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1627')), "mask": "24", "vlan": "",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1623')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1622')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "",
                                                                         "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]}],
            "dpRoutes": [], "dhcpFailover": {}}

        for i in range(10):
            try:
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecva_ne, ecva_deployment)
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvc_ne, ecvc_deployment)
                postGmsRestSession(GmsRestURL.HAGROUPS, {})
                break
            except Exception as e:
                self.step.genStep("Failed to restore deployment: %s." % e)
                self.step.genStep("Sleep 30 seconds and try again.")
                time.sleep(30)
        if i == 9:
            raise Exception("Failed to restore deployment.")

    def verifyTunnelForHA(self):
        tunnel_for_ha = ['Passthrough_MPLS1_ForHA', 'Passthrough_INET1_ForHA']
        for index, tunnel in enumerate(tunnel_for_ha):
            self.step.genStep("Verify tunnel %s is up." % tunnel)
            flag = False
            for loop in range(10):
                response = self.spsessions[index].execute("show interfaces tunnel %s summary" % tunnel)
                if 'Up -' in response:
                    flag = True
                    break
                self.step.genInfo("Sleep 10 seconds.")
                time.sleep(10)
            assert_true(flag, "Tunnel %s is not up as expected." % tunnel)

    def getApplianceID(self):
        sps = [ApMgmGlobals.getApplianceByIndex('a'), ApMgmGlobals.getApplianceByIndex('c')]
        if SystemVxoaDhcpFailoverTemp.ECVA_NEPK == None and SystemVxoaDhcpFailoverTemp.ECVC_NEPK == None:
            ids = []
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            mgmt_ips = [sps[0]['mgmt_addr'], sps[1]['mgmt_addr']]
            for mgmt_ip in mgmt_ips:
                for app in appliances:
                    if mgmt_ip == app['IP']:
                        ids.append(app['id'])
                        break
            SystemVxoaDhcpFailoverTemp.ECVA_NEPK, SystemVxoaDhcpFailoverTemp.ECVC_NEPK = ids
        self.step.genStep(
            "Appliance %s NEPK: %s, appliance %s NEPK: %s." % (sps[0]['name'], SystemVxoaDhcpFailoverTemp.ECVA_NEPK,
                                                               sps[1]['name'], SystemVxoaDhcpFailoverTemp.ECVC_NEPK))
        return [SystemVxoaDhcpFailoverTemp.ECVA_NEPK, SystemVxoaDhcpFailoverTemp.ECVC_NEPK]


    def Update_vrf_deployment(self,session,interface,vrf,vrf_zone_id=None):

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        if vrf_zone_id==None:
            vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
            zone_id=vrf_zone[str(vrf)]["0"]["id"]
        else:
            zone_id=vrf_zone_id
        for i in json_data["modeIfs"]:
            if i["ifName"]==interface:
                logger.info(i["applianceIPs"][0]["vrf"])
                for j in i["applianceIPs"]:
                    j["vrf"]=vrf
                    j["zone"] = zone_id
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)


    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))



    def verifyFailoverStateNormal(self):
        result = False
        self.step.genStep("Verify my state and peer state all get to normal.")
        for i in range(1, 30):
            self.step.genInfo("Sleep 10 seconds.")
            time.sleep(10)
            state = getGmsRestSession(GmsRestURL.DHCPCONFIG_STATE_FAILOVER_NEPK % self.ecva_ne)
            if not state:
                continue
            latest_state = state[str(sorted(map(int, list(state.keys())))[-1])]
            my_state = latest_state['mystate']
            peer_state = latest_state['partnerstate']
            self.step.genInfo("Loop #%s: my state: %s, peer state: %s." % (i, my_state, peer_state))
            if my_state == 'normal' and peer_state == 'normal':
                result = True
                break
        assert_true(result)


    def verifyConfigFile(self, spsession, exp_config):
        self.step.genStep("Verify config file /etc/dhcpd.conf is the same with the configuration.")
        applianceCliToShell(spsession)
        act_config = spsession.execute("cat /etc/dhcpd.conf").splitlines()
        exp_config = exp_config.splitlines()
        applianceShellToCli(spsession)
        for i in range(len(act_config)):
            assert_equal(act_config[i].strip(), exp_config[i].strip(),
                         "Not equal, act: %s, exp: %s." % (act_config[i], exp_config[i]))

    def rebootAppliances(self):
        self.skip_errors = True
        self.step.genStep("Reboot appliance.")
        for spsession in self.spsessions:
            spsession.execute("write memory")
            spsession.execute("reboot")
        assert_true(session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=1200, rebootTimeout=1200,
                                                      final_wait=60))
        list(map(lambda x: x.close(), self.spsessions))
        for sp in self.sp_names:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        #self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.skip_errors = False

    def setupTcpdump(self):
        self.pcap_names = ["%s.pcap" % self.sps[0]['name']]
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("nohup tcpdump -i lan0 -s 0 -w %s > /dev/null &" % self.pcap_names[0])
        applianceShellToCli(self.spsessions[0])

    def killTcpdump(self):
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall -9 tcpdump")
        applianceShellToCli(self.spsessions[0])

    def verifyTunnelsUpCount(self, spsession, max_tun, loops=10, interval=10, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        logging.info("Verify expected number of tunnels are created and up/active on %s." % spsession.hostname)
        enough_tunnels = False
        for j in range(loops):
            logging.info("loops: %s, executing show tunnel summary on %s" % (j, spsession.hostname))
            response = spsession.execute("show tunnel summary")
            count1 = response.count("Up - ")
            count2 = len(re.findall("passThrough_.*Up - ", response))
            if passthroughinclude:
                count = count1
                logging.info("%s tunnels are created and up/active on %s." % (count, spsession.hostname))
            else:
                count = count1 - count2
                if count > 0:
                    logging.info("%s tunnels are created and up/active except passThrough tunnels on %s." % (count, spsession.hostname))
                else:
                    logging.info("0 tunnels are created and up/active %s." % spsession.hostname)
            if count >= max_tun:
                enough_tunnels = True
                break
            time.sleep(interval)
        assert_true(enough_tunnels, "Expected number of up tunnels are not setup on %s." % spsession.hostname)


    def verifyBothAppliancesNormal(self):
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)
        self.step.genStep("Verify both appliances reach Normal state.")
        applianceCliToShell(self.spsessions[0])
        msgs = self.spsessions[0].execute('cat /var/log/messages|grep -i "Both servers normal"')
        applianceShellToCli(self.spsessions[0])
        assert_true(msgs)



    def restore(self):
        pass

    def systemVxoaSecureLoggingTemp(self):
        self.step.genInfo("===========================================================")
        self.step.genInfo("Verify user config")
        self.step.genInfo("===========================================================")
        self.before()
        sp = self.sps[0]
        appliancePostBySp(RestURL.LOGGING_REMOTE, [], sp)
        self.clearLogs()
        self.configPortOnServer(protocol="tcp",sess=self.tgs[0]['tgsess'],port=self.drive_data['default_port'][0])

    def configPortOnServer(self,protocol,port,sess=None,tcp_ssl=False):
        self.clear_buffer(sess)
        self.step.genInfo("Configure rsyslog server with protocol %s port %s"%(protocol,port))
        if tcp_ssl:
            out1= sess.execute('rm -f /etc/rsyslog.conf')
            out = sess.execute('yes | cp -rf /etc/rsyslog.conf.tcpssl /etc/rsyslog.conf')
        else:
            out1= sess.execute('rm -f /etc/rsyslog.conf')
            out = sess.execute('yes | cp -rf /etc/rsyslog.conf.tcpudp /etc/rsyslog.conf')
        time.sleep(5)
        cli_cmd = f'''sed -i -e 's/type="im{protocol}" port=".*"/type="im{protocol}" port="{port}"/g' /etc/rsyslog.conf\n'''
        out=sess.execute(cli_cmd)
        self.clear_buffer(sess)
        out=sess.execute('service rsyslog restart')


    def changeAuthMode(self,session=None,authmode="certvalid"):
        self.clear_buffer(session)
        if authmode != "anon":
            cli_cmd = f'''sed -i -e 's/StreamDriver.Authmode=".*"/StreamDriver.Authmode="x509\/{authmode}"/g' /etc/rsyslog.conf\n'''
        else:
            cli_cmd = f'''sed -i -e 's/StreamDriver.Authmode=".*"/StreamDriver.Authmode="{authmode}"/g' /etc/rsyslog.conf\n'''
        out = session.execute(cli_cmd)
        self.clear_buffer(session)
        out = session.execute('service rsyslog restart')


    def verifylogging(self,session=None,sp=None,log_enable=True):
        self.step.genInfo("Verify remote server logging")
        self.clear_buffer(session)
        self.clearLogs()
        time.sleep(5)
        if sp == None:
            sp = self.sps[0]

        #ecv_logs = self.tgs[0]['tgsess'].execute('tail -n 20 /var/log/messages | grep %s' % sp['name'])
        tg_cli_execute = ["pkill tail","> /etc/out.txt","tail -f -n 1 /var/log/messages | grep %s >> /etc/out.txt&"%sp['name'],"cat /etc/out.txt"]

        for cli_cmd in tg_cli_execute:
            self.clear_buffer(session)
            out = session.execute(cli_cmd)
        '''
        out= session.execute("pkill tail")
        logger.info(out)
        out= session.execute("> /etc/out.txt")
        logger.info(out)
        out1=session.execute("tail -f -n 1 /var/log/messages | grep %s >> /etc/out.txt&"%sp['name'])
        logger.info(out1)
        time.sleep(2)
        ecv_logs = session.execute("cat /etc/out.txt")
        '''
        ecv_logs=out
        logger.info(ecv_logs)

        if log_enable:
            self.step.genInfo("Verify log file that it has logs from %s"% sp['name'])
            assert_true(ecv_logs)
            self.step.genInfo("Logs from %s is present in remote server log"%sp['name'])
        else:
            self.step.genInfo("Verify log file that it has no logs from %s" % sp['name'])
            assert_false(ecv_logs)
            self.step.genInfo("Logs from %s is not present in remote server log as expected" % sp['name'])

    def genCert(self,tg,sp_name):
        '''
        openssl ecparam -name prime256v1 -genkey -noout -out client1.key
        openssl req -new -sha256 -key client1.key -out client1.csr -subj "/C=US/ST=Denial/L=Springfield/O=Dis/CN=www.example.com"
        openssl x509 -req -in client1.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out client1.crt -days 1000 -sha256
        '''
        self.clear_buffer(tg['tgsess'])
        tg['tgsess'].execute('cd /root/New_certs')
        self.clear_buffer(tg['tgsess'])
        cli_cmd = f"openssl ecparam -name prime256v1 -genkey -noout -out {sp_name}.key;openssl req -new -sha256 -key {sp_name}.key -out {sp_name}.csr -subj '/C=US/ST=Denial/L=Springfield/O=Dis/CN=www.example.com';openssl x509 -req -in {sp_name}.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out {sp_name}.crt -days 1000 -sha256"
        tg['tgsess'].execute(cli_cmd)

    def getCert(self,tg,sp_name):
        self.clear_buffer(tg['tgsess'])
        tg['tgsess'].execute('cd /root/New_certs')
        self.clear_buffer(tg['tgsess'])
        certificateData = tg['tgsess'].execute('cat %s.crt'%sp_name)
        self.clear_buffer(tg['tgsess'])
        keyData = tg['tgsess'].execute('cat %s.key'%sp_name)
        keyPassPhrase = ""
        sslCert = [certificateData,keyData,keyPassPhrase]
        return sslCert

    def clear_buffer(self,*child):
        for s in child:
            try:
                s.sendline(' ')
                s.sendline('')
                time.sleep(4)
                s.read_nonblocking(1000000,2)
            except pexpect.TIMEOUT:
                pass
            finally:
                s.prompt(1)


    def configACL(self, state='enable'):
        self.step.genStep("Config(%s) ACL: %s" % (state, self.acl_name))
        for sp, sess in enumerate(self.spsessions):
            for acl in self.acl_config:
                if state == 'disable':
                    self.step.genStep("Remove Access-List %s from appliance %s" % (acl[0], self.sp_names[sp]))
                    sess.execute('no access-list %s %s' % (self.acl_name, acl[0]))
                else:
                    self.step.genStep("Add Access-List %s on appliance %s" % (acl[0], self.sp_names[sp]))
                    sess.execute('access-list %s %s %s matchstr %s' % (self.acl_name, acl[0], acl[2], acl[1]))
                    sess.execute('access-list %s %s comment ""' % (self.acl_name, acl[0]))
            time.sleep(5)

    def configInterfaceLabel(self):
        self.step.genStep("Interface Lables, lan: [%s], wan: [%s]" % (self.lan_labels, self.wan_labels))
        self.step.genStep("Use label MPLS1 for SP1 wan0 SP2 wan0 SP3 wan0 and SP4 wan0")
        wan0_label = int(self.wan_labels['MPLS1'])
        self.step.genStep('Config interface labels on %s' % self.sp_names[0])
        self.spsessions[0].execute('system router rtr2 ip %s label %s' % (self.sp1wan0, wan0_label))
        self.spsessions[0].execute('write memory')
        self.step.genStep('Config interface labels on %s' % self.sp_names[1])
        self.spsessions[1].execute('system router rtr2 ip %s label %s' % (self.sp2wan0, wan0_label))
        self.spsessions[0].execute('write memory')
        self.step.genStep('Config interface labels on %s' % self.sp_names[2])
        self.spsessions[2].execute('system router rtr3 ip %s label %s' % (self.sp3wan0, wan0_label))
        self.spsessions[0].execute('write memory')
        self.step.genStep('Config interface labels on %s' % self.sp_names[3])
        self.spsessions[3].execute('system router rtr2 ip %s label %s' % (self.sp4wan0, wan0_label))
        self.spsessions[0].execute('write memory')

    def configOverlayManagerProperties(self, state='enable'):
        self.step.genStep("Config Overlay Manager Settings to %s auto flow re-classify" % state.capitalize())
        com_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.step.genInfo("Get com_data: \r\n%s" % com_data)
        com_data['enable'] = True if state == 'enable' else False
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, com_data)
        self.step.genInfo(ret)

    def createOverlay(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.step.genStep("Setup Overlay")
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {
            "name": ol,
            "topology": {
                "topologyType": 1,
                "hubs": [],
                "useRegions": False,
                "externalHubs": []
            },
            "match": {
                "acl": self.acl_name
            },
            "brownoutThresholds": {
                "loss": 0,
                "latency": 0,
                "jitter": 0
            },
            "wanPorts": {
                "primary": [
                    self.wan_labels['MPLS1']
                ],
                "secondary": [],
                "backup": [],
                "multiCrossConnect": {}
            },
            "bondingPolicy": 2,
            "useBackupOnBrownout": False,
            "pathLoading": 3,
            "minFecPercentage": 2,
            "maxFecPercentage": 20,
            "disqualifyBehavior": 1,
            "linkReorderFrequency": 2,
            "minPOCWait": 5,
            "maxPOCWait": 100,
            "fecWaitTime": 80,
            "useSecondaryOnBrownout": False,
            "wanLabelMap": {
                "1": {
                    "priority": 0,
                    "cost": 0,
                    "boundaryBehavior": 1
                }
            },
            "trafficClass": "1",
            "tunnelUsagePolicy": {
                "1": {
                    "condition": 1,
                    "links": [
                        "1-1"
                    ]
                },
                "2": {
                    "condition": 2,
                    "links": [
                        "1-1"
                    ]
                }
            },
            "boostTraffic": False,
            "overlayFallbackOption": "3",
            "lanDscp": "trust-lan",
            "wanDscp": "be",
            "internetPolicy": {
                "policyList": [
                    "backhaul_via_overlay"
                ],
                "localBreakout": {
                    "primary": [],
                    "backup": []
                },
                "pathLoad": 1,
                "serviceLevelObjective": 1,
                "brownoutLossThreshold": 0,
                "brownoutLatencyThreshold": 0,
                "brownoutJitterThreshold": 0,
                "bandwidthThreshold": 80,
                "excludeBrownoutLinks": False
            },
            "zoneId": 0
        }

        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep('Sleep 60 seconds')
        time.sleep(60)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep(
                "Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay on %s" % sess.hostname)
            self.verifyTunnelsUpCount(sess, max_tun=2, loops=10, interval=20)

    def getAllApplianceID(self):
        sps = [ApMgmGlobals.getApplianceByIndex('a'),ApMgmGlobals.getApplianceByIndex('b'), ApMgmGlobals.getApplianceByIndex('c'),ApMgmGlobals.getApplianceByIndex('d')]
        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        mgmt_ips = [sps[0]['mgmt_addr'], sps[1]['mgmt_addr'],sps[2]['mgmt_addr'],sps[3]['mgmt_addr']]
        for mgmt_ip in mgmt_ips:
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        self.ECVA_NEPK, self.ECVB_NEPK, self.ECVC_NEPK, self.ECVD_NEPK = ids
        self.step.genStep(
            "Appliance %s NEPK: %s, appliance %s NEPK: %s, appliance %s NEPK: %s appliance %s NEPK: %s." % (sps[0]['name'], self.ECVA_NEPK,
                                                           sps[1]['name'], self.ECVB_NEPK,sps[2]['name'], self.ECVC_NEPK,sps[3]['name'], self.ECVD_NEPK))
        return [self.ECVA_NEPK, self.ECVB_NEPK, self.ECVC_NEPK, self.ECVD_NEPK]

    def clearLogs(self,tg=''):
        self.step.genInfo("Clear log file")
        if tg == '':
            tg = self.tgs[0]['tgsess']
        #self.clear_buffer(self.tgs[0]['tgsess'])
        tg.execute("> /var/log/messages")

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", vlan_id=10,vlan_int_ip=None, appliance_name="spc"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                vlan_ip = vlan_int_ip
                vlan_id = vlan_id
                vlan_next = ""
                subInterface_data = {
                    "ip": vlan_ip,
                    "mask": "24",
                    "vlan": vlan_id,
                    "subif": None,
                    "wanNexthop": "",
                    "wanSide": False if interface_name.startswith("lan") else True,
                    "lanSide": False if interface_name.startswith("wan") else True,
                    "dhcp": False,
                    "harden": 0,
                    "behindNAT": "none",
                    "label": "",
                    "maxBW": {"outbound": "4000"}
                }
                mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        return ret

    def edit_appliance_hostfile(self, sess, host_details):
        applianceCliToShell(sess)
        output = sess.execute("cat /etc/hosts")
        if host_details in output:
            pass
        else:
            self.step.genStep("Modify appliance /etc/hosts file.")
            sess.execute(f"echo '{host_details}' >> /etc/hosts")
            sess.execute("cat /etc/hosts")

        applianceShellToCli(sess)


    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.restore()
            #self.setupHAWithDHCP()
            for sp in self.sps:
                appliancePostBySp(RestURL.LOGGING_REMOTE, [], sp)

            self.configPortOnServer(protocol="tcp", sess=self.tgs[0]['tgsess'], port=self.drive_data['default_port'][0])
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
