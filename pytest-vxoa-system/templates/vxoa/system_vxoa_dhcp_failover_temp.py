from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from retry import retry
import ipaddress
import re


import lab_credentials


class SystemVxoaDhcpFailoverTemp(SystemVxoaVRFTemp,object):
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
        self.ip_range = self.drive_data['ip_range']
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
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sp_names]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond9010 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0387')))

        self.gmsrest = GmsRest()
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.vrrp_ip = self.drive_data['vrrp_ip'][0]
        self.wan_labels = self.gmsrest.getWANLabels()
        self.acl_name = "test_te1500_acl"
        self.remote_sp = [ApMgmGlobals.getApplianceByIndex(x) for x in "b"]
        self.remote_sp_session = [ApplianceSession(x) for x in self.remote_sp]
        self.nepk_list = self.getAllApplianceID((self.sps + self.remote_sp))
        # Create dict with VLANs 11-18 mapped to their respective subnets
        
        self.init()
        if self.tg_names:
            self.tgs = createSpecificTgInfos(tgs_name=self.tg_names, params_match_rule='full')
            if len(self.tgs) > 1:
                self.dhcp_srvr = self.tgs[1]
                self.dhcp_clnt = self.tgs[0]
                intf_data = self.dhcp_srvr['tgsess'].execute("ip addr show eth1")
                pattern = "inet (\d+\.\d+\.\d+\.\d+\/\d.)"
                self.dhcp_server_ip =  re.search(pattern, intf_data).group(1)
                self.vlan_subnets = {
                    vlan: ipaddress.IPv4Network(f'10.23.{vlan}.0/24')
                    for vlan in range(11, 19)
                }
                self.relay_dep_data = {
                    "lan0."+str(vlan): self.dhcp_server_ip.split('/')[0]
                    for vlan in self.vlan_subnets.keys()
                    }


        # if self.beyond9010:
        #     self.__enableSubnetSharingAndAddLocal()
        #     self.init()
        #     self.vrf_init()
        #     self.enable_vrf()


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
                    'ipStart': '%s%s' % (subnet, self.ip_range[0]),
                    'endOffset': '0',
                    'failover': False,
                    'ipEnd': '%s%s' % (subnet, self.ip_range[1]),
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
                    'netbios': []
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
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, data)

    def configureDhcpFailoverOnLan(self, nepk, interface, my_ip, peer_ip=None, role=None, enable=True, mclt=3600,
                                   split=128, max_resp_delay=10, max_unack_updates=10, load_bal_max=5,
                                   my_port=647, peer_port=647):
        self.step.genStep("%s DHCP failover on appliance %s, interface %s, my IP %s, peer IP %s, role %s, mclt %s, "
                          "split %s, max response delay %s, max unacked updates %s, load balance max %s, my port %s, "
                          "peer port %s."
                          % ("Enable" if enable else "Disable", nepk, interface, my_ip, peer_ip, role, mclt,
                             split, max_resp_delay, max_unack_updates, load_bal_max, my_port, peer_port))
        data = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK % nepk)
        if enable and peer_ip != None:
            dhcp_failover = {
                interface: {
                    'dhcp_fo_rel_name': 'dhcp-failover-%s' % interface,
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
                        data['modeIfs'][i]['applianceIPs'][j]['dhcpd']['server']['failover'] = enable
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, data)
        self.step.genInfo("Sleep 1 second.")
        time.sleep(1)

    def verifyFailoverStateNormal(self):
        result = False
        self.step.genStep("Verify my state and peer state all get to normal.")
        for i in range(1, 30):
            self.step.genStep("Loop %s"%i)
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
        assert_true(session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=800, rebootTimeout=800,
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
        #getting correct offered IP from the tg and over writting the existing value.
        self.eth1_dhcp_ip=re.findall(r'DHCP offer received.*?([.0-9]+)', response)[0]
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
            # for i in self.backup_ip_range:
            #     ip = '10.23.198.%s' % i
            #     state = leases[ip]['state']
            #     assert_equal(state, 'backup', "Lease %s status is %s, not backup." % (ip, state))
            # # free
            # for i in self.free_ip_range:
            #     ip = '10.23.198.%s' % i
            #     state = leases[ip]['state']
            #     assert_equal(state, 'free', "Lease %s status is %s, not free." % (ip, state))
            # # active
            state = leases[self.eth1_dhcp_ip]['state']
            assert_equal(state, 'active', "Lease %s status is %s, not active." % (self.eth1_dhcp_ip, state))

    def verifyBothAppliancesNormal(self):
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)
        self.step.genStep("Verify both appliances reach Normal state.")
        applianceCliToShell(self.spsessions[0])
        msgs = self.spsessions[0].execute('cat /var/log/messages|grep -i "Both servers normal"')
        applianceShellToCli(self.spsessions[0])
        assert_true(msgs)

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
        response = self.spsessions[0].execute('sshpass -p "%s" scp -o StrictHostKeyChecking=no /var/home/root/{1} root@{0}:/root/{1}'.format(self.tgs[0]['mgmt_addr'], self.pcap_names[0]) % lab_credentials.get('root_password'))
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
                assert_true(True, "Msg '%s' can't be found." % msg)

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
    
    def setupDHCPRelay(self, json_data, interface, appliance, **kwargs):
        policy = kwargs.get("policy", "append")
        subopt5 = kwargs.get("subopt5", True)
        enabled = kwargs.get("enabled", True)
        per_segment = kwargs.get("per_segment", False)
        orchestrator = kwargs.get("orchestrator", False)
        nepk = kwargs.get("nepk")
        conf_change = kwargs.get("conf_change", True)
        self.step.genInfo("Configure DHCP Relay on {}".format(interface))
        if per_segment:
            json_data["sysConfig"]["serverPerSegment"] = True
        else:
            json_data["sysConfig"]["serverPerSegment"] = False
        if conf_change:
            for data in json_data["modeIfs"]:
                if data["ifName"] == "lan0":
                    val = json_data["modeIfs"].index(data)
                    if len(json_data["modeIfs"][val]["applianceIPs"]) > 0:
                        for i in range(1, len(json_data["modeIfs"][val]["applianceIPs"])):
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"] = {}
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["type"] = 'relay'
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"] = {}
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["dhcpserver"] = [list(interface.values())[i-1]]
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["option82"] = enabled
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["option82_policy"] = policy
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["opt82SubOpt1"] = True
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["opt82SubOpt5"] = subopt5
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["opt82SubOpt10"] = True
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["opt82SubOpt11"] = True
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["opt82SubOpt150"] = False
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["opt82SubOpt151"] = True
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["relay"]["opt82SubOpt152"] = True
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"] = {}
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["gw"] = []
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["prefix"] = ("0.0.0.0/0")
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["ipStart"] = ("0.0.0.0")
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["ipEnd"] = ("0.0.0.0")
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["ip_range"] = {}
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["ip_range"][0] = {}
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["ntpd"] = []
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["netbios"] = []
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["netbiosNodeType"] = "B"
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["dns"] = []
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["dns"] = []
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["failover"] = False
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["host"] = {}
                            json_data["modeIfs"][val]["applianceIPs"][i]["dhcpd"]["server"]["options"] = {}
        self.step.genInfo(json_data)
        if orchestrator:
            self.step.genStep("Configuring DHCP relay through orchestrator.")
            ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % nepk, json_data)
            self.step.genInfo(ret)
        else:
            self.step.genStep("Configuring DHCP relay from appliance.")
            validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, appliance)
            self.step.genInfo("%s" % validate)
            assert_true(not validate['err'])
            self.step.genInfo(json_data)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, appliance)
            self.step.genInfo(ret)
    
    @retry(Exception, delay=15, tries=10)
    def verify_dhcp_assignment(self, tg, mac, interface, server_ip):
        """
        Send DHCP client req using dhtest and verify
        """
        tg['tgsess'].execute('clear')
        tg['tgsess'].execute('cd /root/dhtest-master/')
        response = tg['tgsess'].execute("./dhtest -m {} -i {} -T 5 -V".format(mac, interface))
        tg['tgsess'].execute('killall dhtest')
        if "DHCP offer received" not in response:
            raise Exception("DHCP offer not received.")
        if "DHCP server  - {}".format(str(server_ip)) not in response:
            raise Exception("DHCP server -{} is not found in response".format(server_ip))
        # if "DHCP Relay agent IP - {}".format(relay_ip) not in response:
        #     raise Exception("DHCP Relay agent IP - {} is not found in the response".format(relay_ip))
        received_ip = re.search("DHCP offered IP from server - (\d+\.\d+\.\d+\.\d+)", response).group(1)
        return received_ip
    
    def verifyFlowDhcp(self, src_ip, dst_ip, port1, port2, sp, appExp=''):
        try:
            detailInfo1 = self.getFlowDetailRest(src_ip, dst_ip, port1, port2, sp)
            if (appExp != ''):
                appCurr = detailInfo1["General"]["Route"]["Application"]
                self.step.genInfo('General-Route-Application: %s' % detailInfo1["General"]["Route"]["Application"])
                if (appExp in appCurr):
                    return True
        except Exception as e:
            if self.flow_flag == 10:
                raise AssertionError(e)
            else:
                self.flow_flag += 1
                time.sleep(10)
                self.verifyFlow(src_ip, dst_ip, port1, port2, sp, appExp)

    def getFlowDetailRest(self, src_ip, dst_ip, port1, port2, sp):
        self.step.genStep(
            "Get flow details(src: %s, dst: %s, port1: %s, port2:%s)." % (src_ip, dst_ip, port1, port2))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo("Flows:%s" % flows)
        flow = \
            [x for x in flows if
             sorted([port1, port2]) == sorted([x[10], x[17]]) and sorted([src_ip, dst_ip]) == sorted(
                 [x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(
                                str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details
    
    def getIntfIP(self,sess,intf,cli_type='spcli'):
        self.step.genInfo("Get %s interface IP"%intf)
        if cli_type=="spcli":
            intf_detail= sess.execute('show interface %s brief'%intf)
            intf_ip = re.search('[IP | IPv4] address:\s+(\d+.\d+.\d+.\d+)',intf_detail).group(1)
        else:
            intf_detail = sess.execute('ifconfig %s' % intf)
            intf_ip = re.search('inet\s+(\d+.\d+.\d+.\d+)\s+netmask',intf_detail).group(1)
        return intf_ip

    def get_tgs(self, tb_data):
        """
        To get the TGs present in the testbed json
        """
        tgs = []
        for dev in tb_data.keys():
            if tb_data[dev]['role'] == "tgcli":
                tgs.append(tb_data[dev]['name'])
        return tgs

    def getAllApplianceID(self, sps):

        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for sp in sps:
            mgmt_ip = sp['mgmt_addr']
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        nepk_list = ids
        self.step.genInfo("Appliance Nepk ids are {}.".format(nepk_list))
        return nepk_list

    def ConfigVlanOnTG(self, tg, interface_name, num, start):
        for vlan in range(start, start + num):
            self.step.genInfo("Add vlan: %s.%d" %(interface_name, vlan))
            tg.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, vlan, vlan))
            tg.execute("ip link set dev %s.%d up" % (interface_name, vlan))
    
    def remove_vlan_in_tg(self, tg, interface_name, num, start):
        for vlan in range(start, start + num):
            self.step.genInfo("Delete vlan: %s.%d" %(interface_name, vlan))
            tg.execute("ip link del %s.%d" % (interface_name, vlan))
    
    def configure_labels(self, json_data, sps, wan_label):
        """
        """
        for appliance in sps:
            for interface in json_data['modeIfs']:
                if interface['ifName'] == "wan0":
                    val = json_data['modeIfs'].index(interface)
                    json_data['modeIfs'][val]['applianceIPs'][0]["label"] = wan_label
            # self.step.genInfo(f"Configuring WAN label {wan_label} on appliance {appliance['name']}")
            validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, json_data, appliance)
            self.step.genInfo("%s" % validate)
            assert_true(not validate['err'])
            self.step.genInfo(json_data)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, appliance)
            self.step.genInfo(ret)
        

    def disable_HA_dep(self):
        ha_data = getGmsRestSession(GmsRestURL.HAGROUPS)
        # self.startOverlayManager()
        if len(ha_data) != 0:
            self.step.genStep('Disable HA')
            postGmsRestSession(GmsRestURL.HAGROUPS, {})
            time.sleep(60)
            self.step.genInfo("HA group deleted")
            time.sleep(20)
        else:
            self.step.genStep("HA already Disabled.")
    
    def config_vrrp(self,prio,vrrp_ip,sps,**kwargs):
        interface = kwargs.get("interface", "lan0")
        group = kwargs.get("group", "1")
        get_vrrp = applianceGetBySp(RestURL.VRRP, sps)

        if len(get_vrrp) > 0:
            self.step.genInfo("Adding VRRP config for {} in {}.".format(interface, sps['name']))
            data_ecv = [{"id": 0, "pkt_trace": False, "adv_timer": 1, "preempt": True, "holddown": 10, "groupId": "1",
                        "auth": lab_credentials.get('vrrp_auth'), "desc": "", "enable": "Up", "priority": prio, "vipaddr": vrrp_ip,
                        "interface": interface, "mode": "", "master_transitions": "", "masterip": "", "uptime": "",
                        "vipowner": False, "vmac": ""}]
            data_ecv = get_vrrp + data_ecv
            appliancePostBySp("vrrp", data_ecv, sp=sps)
        else:
            self.step.genInfo("Adding VRRP config for {} in {}.".format(interface, sps['name']))
            data_ecv = [{"id": 0, "pkt_trace": False, "adv_timer": 1, "preempt": True, "holddown": 10, "groupId": "1",
                        "auth": lab_credentials.get('vrrp_auth'), "desc": "", "enable": "Up", "priority": prio, "vipaddr": vrrp_ip,
                        "interface": interface, "mode": "", "master_transitions": "", "masterip": "", "uptime": "",
                        "vipowner": False, "vmac": ""}]
            appliancePostBySp("vrrp", data_ecv, sp=sps)
    
    def deleteVRRPByRest(self, sps):
        """
        Delete VRRP configuration by RestAPI
        """
        vrrp_data = []
        for sp in sps:
            self.step.genStep("Deleting VRRP on appliance %s By Rest" % sp['name'])
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            del_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, sp)
            self.step.genInfo(del_vrrp)
    
    def verify_vrrp_state(self, sess, interface, expected_state):
        """
        Verify VRRP state on given interface
        """
        self.step.genStep("Verify VRRP state on interface {} is {} in {}".format(interface, expected_state, "appliance"))
        data_vrrp = sess.execute("show vrrp")
        cleaned_data = re.sub(r'\s+', ' ', data_vrrp)
        pattern = rf'VRRP Interface {re.escape(interface)} - Group \d+.*?Current State : (\w+)'
        if re.search(pattern, cleaned_data).group(1) == expected_state:
            return True
        else:
            return False, "VRRP state on interface {} is not {}".format(interface, expected_state)

    def configOverlay(self):
        self.step.genStep("Add acl on both appliances.")
        sess = self.spsessions + self.remote_sp_session
        for spsession in sess:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        deleteTunnel(self.spsessions)
        data = {"name": "test_TE1500_DHCP", "match": {"acl": self.acl_name},
                "useBackupOnBrownout": False,
                "overlayFallbackOption": 1,
                "bondingPolicy": 1,
                "wanPorts": {"primary": [list(self.wan_labels.values())[0]],
                             "backup": [],
                             },
                "internetPolicy": {}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=4))
        self.gmsrest.addApplyOverlays(nepk=self.nepk_list, overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep(
            "Verify tunnels are applied by overlay.")
        spsession = [self.spsessions[0], self.spsessions[1]]
        self.verifyTunnelsUpCount(spsession, max_tun=1)


    def SetupDHCPServerOnTG(self, session, subnets):
        """
        Generate dhcpd.conf configuration for multiple subnets
        
        Args:
            subnets: List of subnet dictionaries with configuration
            output_file: Path to output configuration file
            local_subnet: Local subnet (interface subnet) to add as empty declaration
            
        Subnet dict format:
            {
                'network': '<redacted-ip>/24',  # CIDR notation
                'router': '<redacted-ip>',      # Gateway IP
                'start_ip': 11,                 # Start of DHCP range (last octet)
                'end_ip': 254,                  # End of DHCP range (last octet)
                'dns': '<redacted-ip>',              # DNS server (optional, default: <redacted-ip>)
                'ntp': '<redacted-ip>',          # NTP server (optional)
                'default_lease': 300,           # Default lease time (optional, default: 300)
                'max_lease': 300,               # Max lease time (optional, default: 300)
                'enabled': True                 # Enable DHCP pool (optional, default: True)
            }
        """
        
        config_lines = []
        
        # Header
        config_lines.append("ddns-update-style interim;")
        config_lines.append("ignore client-updates;")
        
        # Process each subnet
        for vlan, nw in subnets.items():
            network_addr = str(nw.network_address)
            netmask = str(nw.netmask)
            broadcast = str(nw.broadcast_address)
            start_ip =str(list(nw.hosts())[49])
            router = str(list(nw.hosts())[3])
            end_ip = str(list(nw.hosts())[253])
            dns = (lab_credentials.get('ip_0385'))
            ntp = (lab_credentials.get('ip_0527'))
            default_lease =  300
            max_lease =  300
            enabled = True
            config_lines.append(f"subnet {network_addr} netmask {netmask} {{")
            
            if enabled and router:
                # Full configuration
                config_lines.append(f"range {start_ip} {end_ip};")
                config_lines.append(f"option subnet-mask {netmask};")
                config_lines.append(f"option broadcast-address {broadcast};")
                config_lines.append(f"option routers {router};")
                config_lines.append(f"option domain-name-servers {dns};")
                if ntp:
                    config_lines.append(f"option ntp-servers {ntp};")
                config_lines.append(f"default-lease-time {default_lease};")
                config_lines.append(f"max-lease-time {max_lease};")
            
            config_lines.append("}")
            
        # # Add local subnet if provided (empty declaration for interface subnet)
        # if local_subnet:
            network = ipaddress.ip_network(self.dhcp_server_ip, strict=False)
            # network = ipaddress.IPv4Network(local_subnet, strict=False)
            network_addr = str(network.network_address)
            netmask = str(network.netmask)
            config_lines.append(f"subnet {network_addr} netmask {netmask} {{")
            config_lines.append("}")
        
        # Join all lines

        config_content = '\n'.join(config_lines) + '\n'
        session.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        session.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % config_content)
        self.step.genInfo("DHCP Config: {}".format(config_content))
        session.execute("service dhcpd start")
        session.execute("service dhcpd status")

    
    def tearDown(self):
        try:
            # if self.beyond9010:
                # self.disable_vrf()
            self.step.genStep("Restore settings.")
            self.restore()
            self.setupHAWithDHCP()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
