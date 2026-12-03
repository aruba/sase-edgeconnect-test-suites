from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import lab_credentials
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
#from templates.vxoa.system_vxoa_dhcp_failover_temp import SystemVxoaDhcpFailoverNewTemp


class SystemVxoaDhcpFailoverNewTemp(SystemVxoaVRFTemp,object):
    """
    Steps of this template:


    author: yizhang
    """
    ECVA_NEPK = None
    ECVC_NEPK = None

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp_names = ['a', 'c']
        self.tg_names = []
        self.ha_subnet = (lab_credentials.get('ip_2853') + '/24')
        self.ip_range = self.drive_data['ip_range1']
        self.ecva_ne, self.ecvc_ne = self.getApplianceID()
        self.subnet = re.findall(r'.*\.', self.tb_params['ecva-lan0-ip'])[0]
        self.mclt = 3600
        self.split = 128
        self.max_resp_delay = 10
        self.max_unack_updates = 10
        self.load_bal_max = 5
        self.my_port = 647
        self.peer_port = 647
        self.exp_config_primary = None
        self.exp_config_secondary = None
        self.process_interface = 'lan0'
        self.eth1_dhcp_ip = (lab_credentials.get('ip_1613'))
        self.mac_address = self.drive_data['mac_address'][0]
        self.dhcp_server = self.tb_params['ecva-lan0-ip']
        self.exp_dhcp_exchange_msgs = []
        self.decode_pcap_parameters = ''

        self.init()
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sp_names]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        if self.tg_names:
            self.tgs = createSpecificTgInfos(tgs_name=self.tg_names, params_match_rule='full')
        
        self.beyond9010 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0387')))
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond820 = compareApplianceVersion(self.spsessions[0], '8.2.0')
        self.beyond830 = compareApplianceVersion(self.spsessions[0], '8.3.0')
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0387')))
        self.beyond9030 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390')))
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))

        if self.beyond9010:
            self.__enableSubnetSharingAndAddLocal()
            self.vrf_init()
            self.enable_vrf()
            self.add_segments(self.all_segments)
            self.enableSubnetSharing_vrf(sps=self.sps)
            self.seg_id = self.get_segment_id(segment="Default")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[2], "lan0", self.seg_id)

        self.ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.init_deploymentjson_ecva = copy.deepcopy(self.ecva_json_data)
        self.ecvc_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.init_deploymentjson_ecvc = copy.deepcopy(self.ecvc_json_data)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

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
                                                                             "ipEnd": (lab_credentials.get('ip_1611')),
                                                                             "gw": [(lab_credentials.get('ip_1607'))], "dns": [(lab_credentials.get('ip_0385'))],
                                                                             "ntpd": [], "netbios": [],
                                                                             "netbiosNodeType": "B", "maxLease": 3600,
                                                                             "defaultLease": 3600, "options": {"1":("255.255.255.0")},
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
                                                                             "ipEnd": (lab_credentials.get('ip_1611')),
                                                                             "gw": [(lab_credentials.get('ip_1607'))], "dns": [(lab_credentials.get('ip_0385'))],
                                                                             "ntpd": [], "netbios": [],
                                                                             "netbiosNodeType": "B", "maxLease": 3600,
                                                                             "defaultLease": 3600, "options": {"12":"tga"},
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

        # ha_data = {"0": {"appliances": [{"nePk": self.ecva_ne, "haIf": "lan1",}, {"nePk": self.ecvc_ne, "haIf": "lan1"}],
        #                      "subnet": self.ha_subnet}}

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
        #postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, {'enable': True})
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enable']=True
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
                                                                             "ipEnd": (lab_credentials.get('ip_1611')),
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
                                                                             "ipEnd": (lab_credentials.get('ip_1611')),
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
        if SystemVxoaDhcpFailoverNewTemp.ECVA_NEPK == None and SystemVxoaDhcpFailoverNewTemp.ECVC_NEPK == None:
            ids = []
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            mgmt_ips = [sps[0]['mgmt_addr'], sps[1]['mgmt_addr']]
            for mgmt_ip in mgmt_ips:
                for app in appliances:
                    if mgmt_ip == app['IP']:
                        ids.append(app['id'])
                        break
            SystemVxoaDhcpFailoverNewTemp.ECVA_NEPK, SystemVxoaDhcpFailoverNewTemp.ECVC_NEPK = ids
        self.step.genStep(
            "Appliance %s NEPK: %s, appliance %s NEPK: %s." % (sps[0]['name'], SystemVxoaDhcpFailoverNewTemp.ECVA_NEPK,
                                                               sps[1]['name'], SystemVxoaDhcpFailoverNewTemp.ECVC_NEPK))
        return [SystemVxoaDhcpFailoverNewTemp.ECVA_NEPK, SystemVxoaDhcpFailoverNewTemp.ECVC_NEPK]

    def configureDhcpServerOnLan(self, nepk, interface, lan_ip, gw=None, enable=True):
        self.step.genStep(
            "Add DHCP Server configuration on appliance %s, interface %s, IP %s, enable %s." % (nepk, interface, lan_ip, enable))
        data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % nepk)
        subnet = re.findall(r'.*\.', lan_ip)[0]
        dhcp_info = {
            'type': 'server',
            'relay':
                {
                    'option82': False,
                    'option82_policy': 'append',
                    'dhcpserver': []
                },
            'server':
                {
                    'gw': [self.tb_params['VRRP_LAN_IP']] if gw==None else gw,
                    'dns': [(lab_credentials.get('ip_0385'))],
                    'ipStart': '%s%s' % (subnet, self.ip_range1[0]),
                    'endOffset': '0',
                    'failover': True,
                    'ipEnd': '%s%s' % (subnet, self.ip_range1[1]),
                    'mask': '24',
                    'host': {},
                    'defGwEnable': False,
                    'prefix': '%s0/24' % subnet,
                    'startOffset': '0',
                    'defaultLease': '3600',
                    'netbiosNodeType': 'B',
                    'maxLease': '3600',
                    'options': {},
                    'ntpd': [],
                    'netbios': [],
                    'ip_range':{}
                }
        }
        for i, intf in enumerate(data['modeIfs']):
            if intf['ifName'] == interface:
                for j, sub_intf in enumerate(intf['applianceIPs']):
                    if sub_intf['ip'] == lan_ip:
                        if enable:
                            data['modeIfs'][i]['applianceIPs'][j]['dhcpd'] = dhcp_info
                        else:
                            data['modeIfs'][i]['applianceIPs'][j]['dhcpd']['type'] = 'none'
                            data['modeIfs'][i]['applianceIPs'][j]['dhcpd']['server'] = {}

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, data)

    def configureDhcpFailoverOnLan(self, nepk, interface, my_ip, peer_ip=None, role=None, enable=True, mclt=3600,
                                   split=128, max_resp_delay=10, max_unack_updates=10, load_bal_max=5,
                                   my_port=647, peer_port=647,lan_ip = '', ip_pool_range= [], options=[]):
        self.step.genStep("%s DHCP failover on appliance %s, interface %s, my IP %s, peer IP %s, role %s, mclt %s, "
                          "split %s, max response delay %s, max unacked updates %s, load balance max %s, my port %s, "
                          "peer port %s."
                          % ("Enable" if enable else "Disable", nepk, interface, my_ip, peer_ip, role, mclt,
                             split, max_resp_delay, max_unack_updates, load_bal_max, my_port, peer_port))
        data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % nepk)
        logger.info("***Data is:%s"%data)
        if enable and peer_ip != None:
            dhcp_failover = {
                interface: {
                    'mclt': mclt,
                    'peer_ip': peer_ip,
                    'load_bal_max': load_bal_max,
                    'role': role,
                    'split': split,
                    'my_ip': my_ip,
                    'max_resp_delay': max_resp_delay,
                    'my_port': my_port,
                    'max_unack_updates': max_unack_updates,
                    'peer_port': peer_port
                }
            }
            data['dhcpFailover'].update(dhcp_failover)
        for i, intf in enumerate(data['modeIfs']):
            if intf['ifName'] == interface:
                for j, sub_intf in enumerate(intf['applianceIPs']):
                    if sub_intf['ip'] == my_ip:
                        logger.info("***i is :%s and j is :%s"%(i,j))
                        data['modeIfs'][i]['applianceIPs'][j]['dhcpd']['server']['failover'] = enable
                        if self.beyond9030:
                            k = 0
                            data["modeIfs"][i]["applianceIPs"][j]["dhcpd"]["server"]["ip_range"] = {}
                            for l in ip_pool_range:
                                data["modeIfs"][i]["applianceIPs"][j]["dhcpd"]["server"]["ip_range"][k] = {}
                                data["modeIfs"][i]["applianceIPs"][j]["dhcpd"]["server"]["ip_range"][k]["start"] = '.'.join(
                                    re.split(r'\.', lan_ip)[0:3]) + "." + str(l[0])
                                data["modeIfs"][i]["applianceIPs"][j]["dhcpd"]["server"]["ip_range"][k]["end"] = '.'.join(
                                    re.split(r'\.', lan_ip)[0:3]) + "." + str(l[1])
                                k = k + 1
                            if len(options) >0:
                                data["modeIfs"][i]["applianceIPs"][j]['dhcpd']['server']['options'] = {}
                                for k in range(len(options)):
                                    self.options_id = options[k][0]
                                    self.options_value = options[k][3]
                                    data["modeIfs"][i]["applianceIPs"][j]['dhcpd']['server']['options'][self.options_id] = self.options_value
                        else:
                            data["modeIfs"][i]["applianceIPs"][j]['dhcpd']['server']['options'] = {}
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, data)
        self.step.genInfo("Sleep 1 second.")
        time.sleep(1)

    def verifyDhcpServerProcessIsNormal(self, sps, sessions, intf):
        for sp in sps:
            alarm_json_data = applianceGetBySp(RestURL.ALARM,sp)
            self.step.genInfo(str(alarm_json_data))
            if "DHCP server mis-configuration" in (str(alarm_json_data)):
                logging.error("DHCP server mis-configuration Alarm seen Please check DHCP server configurations")
            else:
                self.step.genInfo("No Alarm - Configuration of DHCP is fine - Proceed")
        self.step.genInfo("Verify DHCP server process is started and is normal")
        for sess in sessions:
            applianceCliToShell(sess)
            dhcp_process = sess.execute("ps -ef | grep dhcpd")
            assert_true('.*/dhcpd.leases %s'%intf, dhcp_process)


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

    def verifyDHCPLeases(self):
        pass

    def verifyDHCPServerProcessStarted(self, interfaces='lan0'):
        self.step.genStep("Verify DHCP Server is started.")
        pids = []
        for spsession in self.spsessions:
            applianceCliToShell(spsession)
            response = spsession.execute("ps -ef|grep dhcp")
            applianceShellToCli(spsession)
            process = "/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases " + interfaces
            assert_true(process in response)
            pids.append(response.split()[1:3])
        self.step.genInfo("Process pids: %s." % pids)
        return pids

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
        assert_true(session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=600, rebootTimeout=600,
                                                      final_wait=60))
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def setupTcpdump(self):
        self.pcap_names = ["%s.pcap" % self.sps[0]['name']]
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("nohup tcpdump -i lan0 -s 0 -w %s > /dev/null &" % self.pcap_names[0])
        applianceShellToCli(self.spsessions[0])

    def killTcpdump(self):
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("killall -9 tcpdump")
        applianceShellToCli(self.spsessions[0])

    def acquireIPAddressFromTg(self):
        """
        Example output:
        [root@dhcpfailover-tga ~]# dhtest -m 00:11:22:33:44:56 -i eth1 -V
        DHCP discover sent	 - Client MAC : 00:11:22:33:44:56
        DHCP offer received	 - Offered IP : <redacted-ip>

        DHCP offer details
        ----------------------------------------------------------
        DHCP offered IP from server - <redacted-ip>
        Next server IP(Probably TFTP server) - 0.0.0.0
        Option no - 53, option length - 1
            OPTION data (HEX)
            02
            OPTION data (ASCII)

        DHCP server  - <redacted-ip>
        Lease time - 0 Days 0 Hours 1 Minutes
        Subnet mask - 255.255.255.0
            Option no - 28, option length - 4
            OPTION data (HEX)
                0A 17 C6 FF
            OPTION data (ASCII)

        ??
        Router/gateway - <redacted-ip>
        DNS server - <redacted-ip>
        ----------------------------------------------------------

        DHCP request sent	 - Client MAC : 00:11:22:33:44:56
        DHCP ack received	 - Acquired IP: <redacted-ip>

        DHCP ack details
        ----------------------------------------------------------
        DHCP offered IP from server - <redacted-ip>
        Next server IP(Probably TFTP server) - 0.0.0.0
        Option no - 53, option length - 1
            OPTION data (HEX)
            05
            OPTION data (ASCII)

        DHCP server  - <redacted-ip>
        Lease time - 0 Days 0 Hours 1 Minutes
        Subnet mask - 255.255.255.0
        Option no - 28, option length - 4
            OPTION data (HEX)
            0A 17 C6 FF
            OPTION data (ASCII)

        ??
        Router/gateway - <redacted-ip>
        DNS server - <redacted-ip>
        ----------------------------------------------------------

        [root@dhcpfailover-tga ~]#

        :return:
        """
        self.releaseIPAddressFromTg()
        self.step.genStep("Sleep 15 seconds.")
        time.sleep(15)
        self.step.genStep("From the LAN clients initiate DHCP Discover messages to the Servers.")
        response = self.tgs[0]['tgsess'].execute("dhtest -m %s -i eth1 -V" % self.mac_address)
        self.step.genInfo("Response: %s." % response)
        lease_time = int(re.findall(r'Lease time.*(\d+).*Minutes', response)[0]) * 60
        renew_time = 0.5 * lease_time
        half_mclt = 0.5 * self.mclt
        dhcp_server_act = re.findall(r'DHCP server.*?([.0-9]+)', response)[0]
        self.step.genInfo("Verify IP Address is allocated by DHCP Server %s." % self.dhcp_server)
        assert_equal(dhcp_server_act, self.dhcp_server)
        self.step.genInfo("Verify IP Address is assigned to eth1.")
        assert_true(re.findall(r'DHCP offer received.*?([.0-9]+)', response))
        self.step.genInfo("Verify renew time is half of MCLT.")
        assert_true(renew_time <= half_mclt)
        self.step.genInfo("Sleep %s second." % half_mclt)
        time.sleep(half_mclt)
        time.sleep(5)

    def releaseIPAddressFromTg(self):
        dhcp_file = self.tgs[0]['tgsess'].execute("ls")
        self.step.genStep("DHCP File: %s." % dhcp_file)
        if self.mac_address in dhcp_file:
            cmd = "dhtest -m %s -i eth1 -r" % self.mac_address
            self.step.genStep("Release IP Address with command: %s." % cmd)
            response = self.tgs[0]['tgsess'].execute(cmd)
            self.step.genInfo("Response: %s." % response)
            assert_true(re.findall(r'DHCP release sent.*%s' % self.mac_address, response))

    def verifyLeasesStatus(self):
        self.step.genStep("Verify leases status, free, backup or active.")
        leases_ecva = getGmsRestSession(GmsRestURL.DHCPCONFIG_LEASES_NEPK % self.ecva_ne)
        leases_ecvc = getGmsRestSession(GmsRestURL.DHCPCONFIG_LEASES_NEPK % self.ecvc_ne)
        for leases in [leases_ecva, leases_ecvc]:
            # backup
            for i in self.backup_ip_range:
                ip = '10.23.198.%s' % i
                state = leases[ip]['state']
                assert_equal(state, 'backup', "Lease %s status is %s, not backup." % (ip, state))
            # free
            for i in self.free_ip_range:
                ip = '10.23.198.%s' % i
                state = leases[ip]['state']
                assert_equal(state, 'free', "Lease %s status is %s, not free." % (ip, state))
            # active
            state = leases[self.eth1_dhcp_ip]['state']
            assert_equal(state, 'active', "Lease %s status is %s, not active." % (self.eth1_dhcp_ip, state))

    def verifyBothAppliancesNormal(self):
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)
        self.step.genStep("Verify both appliances reach Normal state.")
        applianceCliToShell(self.spsessions[0])
        msgs = self.spsessions[0].execute('cat /var/log/messages|grep -i "Both servers normal"')
        applianceShellToCli(self.spsessions[0])
        # assert_true(msgs)

    def verifyFullLeaseSent(self):
        self.step.genStep("Verify after renewal, client was updated with full lease.")
        leases = self.tgs[0]['tgsess'].execute("cat /var/lib/dhclient/dhclient.leases").split("lease {")
        self.step.genInfo("Leases: %s." % leases)
        old_lease = leases[-2]
        new_lease = leases[-1]
        old_renew_time = re.findall(r'renew.*?(\d+:\d+:\d+)', old_lease)[0]
        new_expire_time = re.findall(r'expire.*?(\d+:\d+:\d+)', new_lease)[0]
        self.step.genInfo("Last lease renew time %s, current lease expire time %s." % (old_renew_time, new_expire_time))
        old_renew_time = datetime.datetime.strptime(old_renew_time, "%H:%M:%S")
        new_expire_time = datetime.datetime.strptime(new_expire_time, "%H:%M:%S")
        assert_true(new_expire_time - old_renew_time <= datetime.timedelta(hours=1))

    def getPcapAndDecode(self):
        cmd = "tshark -r %s -d tcp.port==%s,dhcpfo %s" % (self.pcap_names[0], self.my_port, self.decode_pcap_parameters)
        self.step.genStep("Get pcap files from appliance.")
        self.tgs[0]['tgsess'].execute('rm -f %s' % self.pcap_names[0])
        applianceCliToShell(self.spsessions[0])
        response = self.spsessions[0].execute('sshpass -p "{2}" scp -o StrictHostKeyChecking=no /var/home/root/{1} root@{0}:/root/{1}'.format(self.tgs[0]['mgmt_addr'], self.pcap_names[0], lab_credentials.get('root_password')))
        self.step.genInfo("Response: %s." % response)
        applianceShellToCli(self.spsessions[0])
        self.step.genStep("Decode pcap file using command: %s." % cmd)
        response = self.tgs[0]['tgsess'].execute(cmd)
        self.step.genInfo("Response: %s." % response)
        return response

    def analyzePcapMessages(self):
        self.step.genStep("Verify dhcp failover servers exchange messages.")
        pcap_file = self.getPcapAndDecode()
        pcap_lines = pcap_file.splitlines()
        index = 0
        for msg in self.exp_dhcp_exchange_msgs:
            pcap_lines = pcap_lines[index:]
            for i, line in enumerate(pcap_lines):
                if re.findall(msg, line):
                    index = i + 1
                    self.step.genInfo("Message '%s' is found." % msg)
                    break
            if i == len(pcap_lines) - 1:
                assert_true(False, "Msg '%s' can't be found." % msg)

    def restore(self):
        pass

    def systemVxoaDhcpFailoverConfigVerificationTemp(self):
        self.configureDhcpFailoverOnLan(nepk=self.ecva_ne, interface='lan0', my_ip=self.tb_params['ecva-lan0-ip'],
                                        peer_ip=self.tb_params['ecvc-lan0-ip'], role='primary', enable=True,
                                        mclt=self.mclt,
                                        split=self.split, max_resp_delay=self.max_resp_delay,
                                        max_unack_updates=self.max_unack_updates,
                                        load_bal_max=self.load_bal_max, my_port=self.my_port, peer_port=self.peer_port)
        self.configureDhcpFailoverOnLan(nepk=self.ecvc_ne, interface='lan0', my_ip=self.tb_params['ecvc-lan0-ip'],
                                        peer_ip=self.tb_params['ecva-lan0-ip'], role='secondary', enable=True,
                                        mclt=self.mclt,
                                        split=self.split, max_resp_delay=self.max_resp_delay,
                                        max_unack_updates=self.max_unack_updates,
                                        load_bal_max=self.load_bal_max, my_port=self.peer_port, peer_port=self.my_port)
        self.verifyConfigFile(self.spsessions[0], self.exp_config_primary)
        self.verifyConfigFile(self.spsessions[1], self.exp_config_secondary)
        self.verifyDHCPServerProcessStarted(self.process_interface)

        self.rebootAppliances()
        self.verifyConfigFile(self.spsessions[0], self.exp_config_primary)
        self.verifyConfigFile(self.spsessions[1], self.exp_config_secondary)
        self.verifyDHCPServerProcessStarted(self.process_interface)

    def verifyDHCPRequestPackage(self, session, tg, interfaceNO, sessioninterface, no_of_clients = 1, mac = [], options=[], options_check=True, options_expect=[], renew= False, static_ip = False, ip_state = "active"):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("killall tcpdump")
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        if mac == []:
            try:
                mac.append(eval(tg_config[0][0]))
            except SyntaxError:
                mac.append(tg_config[0][0])
        logger.info(mac)
            #mac = ast.literal_eval(mac)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        if no_of_clients > 1 and len(mac) <= 1:
            self.step.genInfo('./dhcp_clients.py -i eth%s -s %s' % (interfaceNO, self.no_of_clients))
            if options_check:
                response = tg['tgsess'].execute(
                    './dhcp_clients.py -i eth%s -s %s -o 1' %(interfaceNO, self.no_of_clients))
            else:
                response = tg['tgsess'].execute(
                    './dhcp_clients.py -i eth%s -s %s' % (interfaceNO, self.no_of_clients))
        else:
            response = ''
            for s_mac in mac:
                self.step.genInfo('./dhtest -m %s -i eth%s -V -T 300' % (str(s_mac), interfaceNO))
                # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -T 300
                if options_check:
                    response += tg['tgsess'].execute(
                    './dhtest -m %s -i eth%s -V -T 300 -l 000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f404142434445464748494a4b4c4d4e4f505152535455565758595a5b5c5d5e5f60616263' % (
                        str(s_mac), interfaceNO))
                else:
                    response += tg['tgsess'].execute(
                        './dhtest -m %s -i eth%s -V' % (str(s_mac), interfaceNO))

        tg['tgsess'].execute('killall dhtest')
        time.sleep(5)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        self.verifyDhcpServerMessage(messResult, is_renew = renew)
        if options_check:
            for line in messResult.splitlines():
                match = re.findall(r'Option ([0-9]+), length [0-9]+: (.*)', line)
                if match:
                    for i in range(len(options)):
                        if (options[i][0] == int(match[0][0])):
                            if (str(options_expect[i][3]) in str(match[0][1])):
                                self.step.genInfo("Configured Option %s Value %s and Actual Option %s Value %s" % (options[i][0], options_expect[i][3], match[0][0], match[0][1]))
                            else:
                                self.step.genInfo("###########Configured Option %s Value %s NOT same as Actual Option %s Value %s" % (options[i][0], options_expect[i][3], match[0][0], match[0][1]))

        client_mac = []
        acquired_ip = []
        for line in response.splitlines():
            mac = re.search(r'discover sent\t - Client MAC : (.*)', line)
            if mac:
                client_mac.append(mac.group(1))
            ip = re.search(r'Acquired IP: (.*)', line)
            if ip:
                acquired_ip.append(ip.group(1))

        clients = list(zip(acquired_ip, client_mac))
        if not static_ip:
            for client_ip in acquired_ip:
                self.verifyDhcpClientLeaseState(acquired_ip=client_ip, state=ip_state)
        return clients

    def get_tg_config(self, tg, interface):
        tgConfig = []
        tg['tgsess'].execute("clear")
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % interface)
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        return tgConfig

    def verifyDhcpServerMessage(self, message, is_renew=False):
        if not is_renew:
            assert_true("DISCOVER" in message or "Discover" in message)
            assert_true("OFFER" in message or "Offer" in message)
        assert_true("REQUEST" in message or "Request" in message)
        assert_true("ACK" in message)


    def verifyDhcpClientLeaseState(self, acquired_ip, state, loop=30):
        self.step.genInfo('Verify lease state for ip %s in state %s'%(acquired_ip, state))
        for i in range(loop):
            dhcp_lease = self.getDhcpLeaseByIp(acquired_ip)
            if len(dhcp_lease) == 0:
                time.sleep(1)
            elif "state" in dhcp_lease:
                if dhcp_lease['state'] != state:
                    time.sleep(1)
                else:
                    break
            else:
                break
        assert_true(dhcp_lease['state'] == state)

    def tearDown(self):
        try:
            # if self.beyond9010:
                # self.disable_vrf()
            self.step.genStep("Restore settings.")
            appliancePostBySp(RestURL.DEPLOYMENT, self.init_deploymentjson_ecva, self.sps[0])
            appliancePostBySp(RestURL.DEPLOYMENT, self.init_deploymentjson_ecvc, self.sps[0])
            self.restore()
            self.setupHAWithDHCP()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
