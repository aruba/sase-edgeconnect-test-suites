import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_interaction_ztp
]
class TestZbfInteractionZTP(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-43624: Check interaction of ZTP and ZFW

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 6
        self.dp_profile = 'ztp'
        self.sp_ids = [int(re.findall(r'\d+', x['id'])[0]) for x in getGmsRestSession(GmsRestURL.APPLIANCE)]
        self.sp_id = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['hostName'] == self.sps[1]['name']][0]['id']
        self.sp_id_new = "%s.NE" % (max(self.sp_ids) + 1)
        self.network_id = "1.Network"
        self.apply_overlays = {self.overlays[0]: None}  # Overlay Business
        self.spa_session = ApplianceSession(self.sps[0])
        self.acl_store_to_corporate = self.drive_data['acls'][1]

    def sendTraffic(self):
        self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
        self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)

    def addDeploymentProfile(self):
        self.step.genStep("Create deployment profile ztp with lan0 in Wireless zone and wan0 in Corporate zone.")
        postGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG, {"id":"","name":self.dp_profile,"config":{"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"","maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecPlus":False,"ecBoost":False,"ecBoostBW":""},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","applianceIPs":[{"ip":"","mask":"","vlan":"","subif":None,"wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{"inbound":"","outbound":""},"zone":0,"dhcpd":{"type":"","server":{"prefix":"","mask":0,"startOffset":0,"endOffset":0,"ipStart":"","ipEnd":"","defGwEnable":False,"gw":[],"dns":[],"ntpd":[],"netbios":[],"netbiosNodeType":"","maxLease":0,"defaultLease":0,"options":{},"host":{}},"relay":{"dhcpserver":[""],"option82":False,"option82_policy":""}}}]},{"devNum":"rtr3","ifName":"wan0","applianceIPs":[{"ip":"","mask":"","vlan":"","subif":None,"wanNexthop":"","wanSide":True,"lanSide":False,"dhcp":False,"harden":1,"behindNAT":"none","label":"","maxBW":{"inbound":"","outbound":""},"zone":0,"dhcpd":{"type":"","server":{"prefix":"","mask":0,"startOffset":0,"endOffset":0,"ipStart":"","ipEnd":"","defGwEnable":False,"gw":[],"dns":[],"ntpd":[],"netbios":[],"netbiosNodeType":"","maxLease":0,"defaultLease":0,"options":{},"host":{}},"relay":{"dhcpserver":[""],"option82":False,"option82_policy":""}}}]}],"dpRoutes":[]}})
        profiles = getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)
        self.dp_profile_id = [x for x in profiles if x['name'] == self.dp_profile][0]['id']
        putGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG_ID % self.dp_profile_id, {"id":self.dp_profile_id,"name":self.dp_profile,"config":{"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"200000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":False,"ecBoostBW":0}},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":"","mask":"","vlan":"","subif":None,"wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":2,"comment":""}]},{"devNum":"rtr2","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":"","mask":"","vlan":"","subif":None,"wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":"","mask":"","vlan":"","subif":None,"wanNexthop":"","wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"2","maxBW":{"outbound":"200000"},"zone":3,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":"","mask":"","vlan":"","subif":None,"wanNexthop":"","wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"200000"},"zone":0,"comment":""}]}],"dpRoutes":[]}})

    def delDeploymentProfile(self):
        self.step.genStep("Delete deployment profile.")
        deleteGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG_ID % self.dp_profile_id)

    def delAppFromGms(self):
        self.step.genStep("Remove appliance %s (%s) from ochestrator." % (self.sps[1]['name'], self.sp_id))
        deleteGmsRestSession(GmsRestURL.APPLIANCE_DELETEFORDISCOVERY_ID % self.sp_id)

    def discoverAppliance(self):
        self.step.genStep("Verify appliance %s is discovered." % self.sps[1]['name'])
        flag = False
        for i in range(10):
            self.step.genInfo("Loop #%s." % (i+1))
            discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
            denied = getGmsRestSession(GmsRestURL.APPLIANCE_DENIED)
            if len(discovered) == 1 and discovered[0]['applianceInfo']['hostname'] == self.sps[1]['name']:
                flag = True
                self.apps = discovered
                break
            elif len(denied) == 1 and denied[0]['applianceInfo']['hostname'] == self.sps[1]['name']:
                flag = True
                self.apps = denied
                break
            else:
                self.step.genInfo("Wait for 15 seconds to ensure the removed appliance is discovered.")
                time.sleep(15)
        assert_true(flag)

    def approveAppliance(self):
        self.step.genStep("Approve appliance %s." % self.sps[1]['name'])
        self.approve_id = self.apps[0]['id']
        self.serial_id = re.sub(r'-', '', self.apps[0]['applianceInfo']['serial'])
        self.approve_app = {"hostName":self.apps[0]['applianceInfo']['hostname'],
                            "serial":self.serial_id,
                            "networkRole":2,
                            "userName":"admin",
                            "IP":self.apps[0]['applianceInfo']['ip'],
                            "groupId":self.network_id,
                            "latitude":None,
                            "longitude":None,
                            "webProtocolType":3,
                            "softwareVersion":self.apps[0]['applianceInfo']['softwareVersion'],
                            "model":"EC-V",
                            "pk":self.approve_id,
                            "approve":True}

        postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % self.approve_id, {"id":self.network_id})
        time.sleep(60)
        #postGmsRestSession(GmsRestURL.APPLIANCE_NEPK % self.sp_id_new, self.approve_app)
        postGmsRestSession(GmsRestURL.APPLIANCE_CHANGEGROUP_ID % self.network_id, {"nePks":[self.sp_id_new]})
        postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % self.sp_id_new, {"preconfigId": "", "wizardData": {
            "applianceExtraInfo": {
                "location": {"city": "Santa Clara", "state": "California", "zipCode": "95050", "country": "US"},
                "contact": {}, "overlaySettings": {"ipsecUdpPort": "12000", "isUserDefinedIPSecUDPPort": False}},
            "coordinates": {"latitude": None, "longitude": None}, "overlayRegion": 0, "password": {"password": lab_credentials.get('lab_password')},
            "subnets": {"options": {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}},
                        "data": {"prefix": {}}}, "labels": {}, "overlays": ["1"], "deployment": {
                "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "200000",
                              "maxInBWEnabled": False, "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False,
                              "singleBridge": False, "inline": True,
                              "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0}},
                "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                    {"ip": self.tb_params["evcb-lan0-ip"], "mask": "24", "vlan": "", "subif": None, "wanNexthop": "", "wanSide": False,
                     "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "5", "maxBW": {},
                     "zone": 2, "comment": ""}]}, {"devNum": "rtr2", "ifName": "lan1", "ifSide": "lan",
                                                   "applianceIPs": [
                                                       {"ip": self.tb_params["evcb-lan1-ip"], "mask": "24", "vlan": "", "subif": None,
                                                        "wanNexthop": "", "wanSide": False, "lanSide": True,
                                                        "dhcp": False, "harden": 0, "behindNAT": "none", "label": "4",
                                                        "maxBW": {}, "zone": 0, "comment": ""}]},
                            {"devNum": "rtr3", "ifName": "wan0", "ifSide": "wan", "applianceIPs": [
                                {"ip": self.tb_params["SP2_APPIP"], "mask": "24", "vlan": "", "subif": None,
                                 "wanNexthop": self.tb_params["wanem1-eth2"], "wanSide": True, "lanSide": False, "dhcp": False,
                                 "harden": 0, "behindNAT": "none", "label": "2", "maxBW": {"outbound": "200000"},
                                 "zone": 3, "comment": ""}]}, {"devNum": "rtr4", "ifName": "wan1", "ifSide": "wan",
                                                               "applianceIPs": [
                                                                   {"ip": self.tb_params["SP5_APPIP"], "mask": "24", "vlan": "",
                                                                    "subif": None, "wanNexthop": self.tb_params["wanem2-eth2"],
                                                                    "wanSide": True, "lanSide": False, "dhcp": False,
                                                                    "harden": 0, "behindNAT": "none", "label": "1",
                                                                    "maxBW": {"outbound": "200000"}, "zone": 0,
                                                                    "comment": ""}]}], "dpRoutes": []},
            "templates": [], "approve": {}, "loopback": {}}})

    def allowSecMap(self, zone_id1, zone_id2):
        self.step.genStep("Allow traffic from zone %s to zone %s, and vice versa." % (zone_id1, zone_id2))
        self.spb_session.execute("sec-map %s_%s 10 match matchstr any" % (zone_id1, zone_id2))
        self.spb_session.execute("sec-map %s_%s 10 misc rule:enable,logging:disable,logging_priority:0" % (zone_id1, zone_id2))
        self.spb_session.execute("sec-map %s_%s 10 set action:allow" % (zone_id1, zone_id2))
        self.spb_session.execute("sec-map %s_%s 10 match matchstr any" % (zone_id2, zone_id1))
        self.spb_session.execute("sec-map %s_%s 10 misc rule:enable,logging:disable,logging_priority:0" % (zone_id2, zone_id1))
        self.spb_session.execute("sec-map %s_%s 10 set action:allow" % (zone_id2, zone_id1))

    def createRoutePolicies(self):
        self.step.genStep("Create route policy on ecva and ecvb to direct the traffic into underlay tunnel.")
        self.tunnel_alias_a = 'to_%s_INET1-INET1'% self.sps[1]['name']
        self.tunnel_alias_b = 'to_%s_INET1-INET1'% self.sps[0]['name']
        tunnel_id_a = re.findall(r'tunnel_\d+', self.spa_session.execute("show tunnel %s summary" % self.tunnel_alias_a))[0]
        tunnel_id_b = re.findall(r'tunnel_\d+', self.spb_session.execute("show tunnel %s summary" % self.tunnel_alias_b))[0]
        self.spa_session.execute("route-map map1 10 match matchstr any")
        self.spa_session.execute("route-map map1 10 set tunnel %s" % tunnel_id_a)
        self.spb_session.execute("route-map map1 10 match matchstr any")
        self.spb_session.execute("route-map map1 10 set tunnel %s" % tunnel_id_b)

    def addSecurityPolicies(self):
        smap = {"data":
                    {"map1":
                         {"1_3":
                              {"prio":
                                   {"10": {"match": {"acl": self.acl_store_to_corporate},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "1_4":
                              {"prio":
                                   {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "1_5":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "1_6":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "2_6":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "3_6":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "4_6":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "5_6":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "6_1":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "6_2":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "6_3":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "6_4":
                              {"prio":
                                   {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "6_5":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "5_1":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "5_3":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "5_4":
                              {"prio":
                                   {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "4_5":
                              {"prio":
                                   {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "4_3":
                              {"prio":
                                   {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "4_1":
                              {"prio":
                                   {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "3_1":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "3_4":
                              {"prio":
                                   {"10": {"match": {"acl": "acl_business"},
                                           "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                           "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "3_5":
                              {"prio":
                                   {"10": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"},
                                           "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                    "65535": {"match": {"acl": ""},
                                              "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                              "gms_marked": False, "set": {"action": "deny"}}}},
                          "8_8":
                              {"prio":
                                  {"10": {"match": {"acl": "acl_business"}, "misc": {"rule": "enable", "logging": "disable"},
                                          "comment": "", "gms_marked": False, "set": {"action": "deny"}},
                                   "65535": {"match": {"acl": ""}, "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                             "gms_marked": False, "set": {"action": "allow"}}}}}},
                "options": {"merge": False, "templateApply": False}}

        list(map(lambda x: appliancePostByIndex(RestURL.SECURITY_MAPS, smap, x), ['b']))

    def configLicense(self, app='b'):
        # After re-approve appliance, need re-config license to boost
        registationData = applianceGetByIndex(RestURL.SPPORTAL_REGISTER, app)['license']
        registationData = dict({'license': registationData})
        registationData['license']['boost']['bandwidth'] = 200000
        registationData['license']['boost']['enable'] = True
        registationData['license']['mini']['enable'] = False
        registationData['license']['plus']['enable'] = True
        appliancePostByIndex(RestURL.SPPORTAL_LICENSES_EC, registationData, app)

    def restore(self):
        self.delDeploymentProfile()
        self.setInterfaceZone(restore=True)
        self.addSecurityPolicies()
        self.configLicense()

    def test_zbf_interaction_ztp(self):
        """
        1. Create deployment profile ZFW-ZTP with lan0 in LAN zone and wan0 in WAN_UL zone and also create a overlay ZFW-ZTP-OL with zone as WAN_OL
        2. Remove the ecvD from the orchestrator
        3. Make sure it's deleted from the orchestrator
        4. Approve the ecvD from the "Discovered Appliances" in orchestrator
        5. while bringing up the appliance, choose the above created deployment profile and overlay
        6. Now ping from tgd to tga
        7. It should get dropped on ecv_D as LAN to WAN_OL is denied by default
        8. Now allow  LAN to WAN_OL  and vice versa on ecv_D and on ecv_A
        9. Now ping should be successful
        10. Create a route policy on ecv_D and  ecv_A to use the underlay using specific source and dest ip's
        11. Now ping from tgd to tga
        12.  It should get dropped on ecv_D as LAN to WAN_UL is denied by default
        13. Now allow  LAN to WAN_UL  and vice versa on ecv_D and on ecv_A
        14.  Now ping should be successful

        :return:
        """
        self.addDeploymentProfile()
        self.delAppFromGms()
        self.discoverAppliance()
        self.approveAppliance()
        self.step.genInfo("Waiting synchronization, 1 min")
        time.sleep(60)  # Waiting synchronization
        self.configLicense()
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        time.sleep(15)
        # Change Firewall Zone on lan0 interface of ecva appliance
        self.changeInterfaceZone(intf_zone={'lan0':'4'} , sp = self.sps[0] , sp_sess=self.spa_session)
        self.app_ecva_zone_change = True
        time.sleep(45)
        self.sendTraffic()
        self.route_priority = '20000'
        self.route_tx_action = 'to_%s_%s' % (self.sps[0]['name'], self.overlays[0])
        self.route_rx_action = 'None'
        self.route_wan_routing = 'to_%s_%s' % (self.sps[0]['name'], self.overlays[0])
        self.route_lan_routing = ''
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_ingress_zone = self.zones[1]
        self.security_egress_zone = self.zones[3]
        time.sleep(30)  # Wait flow stable
        self.verifyFlowDetail()
        self.abortTraffic()

        self.allowSecMap(self.zone_ids[1], self.zone_ids[3])

        self.sendTraffic()
        self.route_priority = '20000'
        self.route_tx_action = 'to_%s_%s' % (self.sps[0]['name'], self.overlays[0])
        self.route_rx_action = 'to_%s_%s' % (self.sps[0]['name'], self.overlays[0])
        self.route_wan_routing = 'to_%s_%s' % (self.sps[0]['name'], self.overlays[0])
        self.route_lan_routing = 'lan0'
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[1], self.zones[3], self.zone_ids[1], self.zone_ids[3])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.security_ingress_zone = None
        self.security_egress_zone = None
        time.sleep(5)
        self.verifyFlowDetail()
        self.abortTraffic()

        self.createRoutePolicies()
        self.changeInterfaceZone(intf_zone={'lan0': '3'}, sp=self.sps[0],sp_sess=self.spa_session)
        time.sleep(45)
        self.sendTraffic()
        self.route_priority = '10'
        self.route_tx_action = self.tunnel_alias_b
        self.route_rx_action = 'None'
        self.route_wan_routing = self.tunnel_alias_b
        self.route_lan_routing = ''
        self.security_priority = None
        self.security_map = None
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_ingress_zone = self.zones[1]
        self.security_egress_zone = self.zones[2]
        time.sleep(5)
        self.verifyFlowDetail()
        self.abortTraffic()

        self.allowSecMap(self.zone_ids[1], self.zone_ids[2])

        self.sendTraffic()
        self.route_priority = '10'
        self.route_tx_action = self.tunnel_alias_b
        self.route_rx_action = self.tunnel_alias_b
        self.route_wan_routing = self.tunnel_alias_b
        self.route_lan_routing = 'lan0'
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[1], self.zones[2], self.zone_ids[1], self.zone_ids[2])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.security_ingress_zone = None
        self.security_egress_zone = None
        time.sleep(5)
        self.verifyFlowDetail()
        self.abortTraffic()