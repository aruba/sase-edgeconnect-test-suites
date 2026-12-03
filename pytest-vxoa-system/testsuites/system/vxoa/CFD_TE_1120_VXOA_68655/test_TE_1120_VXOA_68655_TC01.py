import lab_credentials
import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re


pytestmark = [
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.systemtest_te_1120_vxoa_68655,
    pytest.mark.test_te_1120_vxoa_68655_tc01
]
class TestTE1120VXOA68655TC01(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-xxxxx: Automation for CFD VXOA-68655 TE-1120
    author: rbaranwal
    Category/group: BGP
    CFD: TE-1120 VXOA-68655
    Supported version: 9.3.x.0
    Test Steps:
    1. Configure the necessary settings on both ECVA1 and ECVA2 to establish the EBGP connection on the wan0 interface.
    2. Once the EBGP connection is established, bring up the IBGP session between ECVA1 and ECVA2.
    3. The routes are learned by ECVA1 with 200 metric and ECVA2 with 250 metric.
    4. On the LAN interface, bring up OSPF on ECVA1 and ECVA2
    5. From the template configure "Route Redistribution Maps" to OSPF.
    6. Select the Orchestrated route-map to "Redistribute routes to OSPF" to ensure the correct traffic routing.
    7. Configure route-map rules on the above Redistribute rtmap from ECVA2.
    8. Once OSPF and BGP sessions are up and routes are advertised correctly, disable OSPF and BGP.
    9. Create a new rule for the route map that OSPF is using as its outgoing route map(from GMS).
    10. Enable OSPF once again.
    11. Create another rule after OSPF is brought up the second time(From GMS and EC).
    """

    def setUp(self):
        self.testbed_name = ApMgmGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vrf_init()
        self.sp1 = self.sps[1]
        self.sp2 = self.sps[2]
        vrs = self.drive_data['vrs']
        self.wan1_ips = self.drive_data['wan1_ips']
        self.lan1_ips = self.drive_data['lan1_ips']
        self.lan0_ips = self.drive_data['lan0_ips']
        self.vr_ips = self.drive_data['vr_ips']
        self.vr_networks = self.drive_data['vr_networks']
        self.router_ids = [(lab_credentials.get('ip_2222')), (lab_credentials.get('ip_2283'))]
        self.vrs = createSpecificVRInfo(vrs)
        self.def_rtmap_bgp_in_sp1 = ""
        self.def_rtmap_bgp_in_sp2 = ""
        self.def_rtmap_ospf = ""
        self.enable_vrf()

    def configVR(self, vrsess, cmd_list=None):
        self.step.genInfo("Configuring VR")
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def configureBGP(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0', asn=2):
        json_data = {"enable":True,"asn":asn,"rtr_id":routerID,"graceful_restart_en":False,"max_restart_time":120,"stale_path_time":150,"remote_as_path_advertise":False}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def disableBGP(self, sp, vrf_id='0'):
        json_data = {"enable": False}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def configureBGPNeighbour(self, sp, interface, neighbour_ip, asn='2', vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % vrf_id, sp)
        json_data[neighbour_ip] = {"self":neighbour_ip,"remote_as":asn,"type":"Branch","next_hop_self":False,"password":"","enable":True,"ka":30,"hold":90,"lcl_interface":interface,"rtmap_inbound":"default_rtmap_bgp_inbound_br","rtmap_outbound":"default_rtmap_bgp_outbound_br"}
        ret = appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def verifyBGPNeighbourState(self, sp, vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_BGP_STATE % vrf_id, sp)
        assert_true(json_data['neighbor']['neighborState'][0]['peer_state_str'] == 'Established')

    def configureOSPFonTG(self, tg):
        tg['tgsess'].execute('systemctl restart ospfd')
        resp = tg['tgsess'].execute('ps ax | grep ospf')
        assert_true('/usr/sbin/ospfd' in ' '.join(resp.split('\r\n')))

    def configureOSPF(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0'):
        json_data = {"enable": True, "routerId": routerID, "redistMapToOSPF": "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def disableOSPF(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0'):
        json_data = {"enable": False, "routerId": routerID, "redistMapToOSPF": "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def clearOSPFconfig(self, sp, routerID=(lab_credentials.get('ip_0149')), vrf_id='0'):
        json_data = {"enable": False, "routerId": routerID, "redistMapToOSPF": "default_rtmap_to_ospf"}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def configureOSPFinterface(self, sp, interface, vrf_id="0"):
        json_data = {interface: {"self": interface, "cost": 1, "area": ("0.0.0.0"), "priority": 1, "transmitDelay": 1,
                   "retransmitInterval": 4, "helloInterval": 10, "deadInterval": 40, "authType": "None",
                   "adminStatus": True}}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def clearConfiguredOSPFinterfaces(self, sp, vrf_id="0"):
        json_data = {}
        ret = appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % vrf_id, json_data, sp)
        self.step.genInfo(ret)

    def verifyOSPFNeighbour(self, sp, vrf_id='0'):
        json_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % vrf_id, sp)
        self.step.genInfo(json_data)
        assert_true(json_data['neighborState'][0]['neighbor_state'] == 'Full')

    def test_te_1120_vxoa_68655_tc01(self):
        spsess = self.spsession[self.sp1['name']]
        spsess.execute("system router rtr4 create interface wan1 wan")
        spsess.execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.wan1_ips[1], self.wan1_ips[0]))
        spsess.execute("system router rtr4 ip %s outbound-max-bw 4000" % self.wan1_ips[1])
        spsess = self.spsession[self.sp2['name']]
        spsess.execute("system router rtr4 create interface wan1 wan")
        spsess.execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.wan1_ips[0], self.wan1_ips[1]))
        spsess.execute("system router rtr4 ip %s outbound-max-bw 4000" % self.wan1_ips[0])

        cmd_list = ["conf t",
                    "router bgp 205",
                    "bgp log-neighbor-changes",
                    "redistribute static",
                    "neighbor %s remote-as 65534" % self.lan1_ips[1],
                    "neighbor %s remote-as 65534" % self.lan1_ips[0],
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)
        cmd_list = ["conf t",
                    "router ospf 20",
                    ("router-id " + lab_credentials.get('ip_1280')),
                    "redistribute connected",
                    ("network %s 0.0.0.255 area 0.0.0.0") % self.vr_networks[0],
                    "router ospf 30",
                    ("router-id " + lab_credentials.get('ip_1277')),
                    "redistribute connected",
                    ("network %s 0.0.0.255 area 0.0.0.0") % self.vr_networks[1],
                    ("network %s 0.0.0.255 area 0.0.0.0") % self.vr_networks[0],
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)

        cmd_list = ["conf t",
                    "router bgp 205",
                    "bgp log-neighbor-changes",
                    "redistribute static",
                    "neighbor %s remote-as 205" % self.lan0_ips[0],
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)
        cmd_list = ["conf t",
                    "router ospf 10",
                    ("router-id " + lab_credentials.get('ip_1256')),
                    "redistribute connected",
                    "redistribute static",
                    ("network %s 0.0.0.255 area 0.0.0.0") % self.vr_networks[2],
                    "router ospf 30",
                    ("router-id " + lab_credentials.get('ip_1259')),
                    "redistribute connected",
                    "redistribute static",
                    ("network %s 0.0.0.255 area 0.0.0.0") % self.vr_networks[3],
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)
        self.configureBGP(self.sp1, routerID=self.router_ids[0], asn=65534)
        self.configureBGPNeighbour(self.sp1, "wan1", self.wan1_ips[0], asn='65534')
        self.configureBGP(self.sp2, routerID=self.router_ids[1], asn=65534)
        self.configureBGPNeighbour(self.sp2, "wan1", self.wan1_ips[1], asn='65534')
        time.sleep(60)
        self.configureBGPNeighbour(self.sp1, "lan1", self.vr_ips[0], asn='205')
        self.configureBGPNeighbour(self.sp2, "lan1", self.vr_ips[1], asn='205')
        time.sleep(60)
        self.verifyBGPNeighbourState(self.sp1)
        self.verifyBGPNeighbourState(self.sp2)
        rtmap_bgp_in = {"default_rtmap_bgp_inbound_br":{"map_type":"bgp-inbound",
                                                      "prio":{"65535":{"set":{"bgp_lcl_pref":"100",
                                                                              "bgp_med":"200","action":"permit"},
                                                                       "match":{"src_proto":"bgp"},"comment":"",
                                                                       "gms_marked":False,"enabled":True}}},
                      "default_rtmap_bgp_inbound_pe":{"map_type":"bgp-inbound",
                                                      "prio":{"65535":{"set":{"action":"permit","bgp_lcl_pref":"100"},
                                                                       "match":{"src_proto":"bgp"},"comment":"",
                                                                       "gms_marked":False,"enabled":True}}}}

        self.def_rtmap_bgp_in_sp1 = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sp1)
        ret_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_bgp_in, self.sp1)
        rtmap_bgp_in = {"default_rtmap_bgp_inbound_br": {"map_type": "bgp-inbound",
                                                         "prio": {"65535": {"set": {"bgp_lcl_pref": "100",
                                                                                    "bgp_med": "250",
                                                                                    "action": "permit"},
                                                                            "match": {"src_proto": "bgp"},
                                                                            "comment": "",
                                                                            "gms_marked": False, "enabled": True}}},
                        "default_rtmap_bgp_inbound_pe": {"map_type": "bgp-inbound",
                                                         "prio": {"65535": {
                                                             "set": {"action": "permit", "bgp_lcl_pref": "100"},
                                                             "match": {"src_proto": "bgp"}, "comment": "",
                                                             "gms_marked": False, "enabled": True}}}}
        self.def_rtmap_bgp_in_sp2 = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.sp2)
        ret_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, rtmap_bgp_in, self.sp2)
        self.configureOSPF(self.sp1, routerID=self.router_ids[0])
        self.configureOSPFinterface(self.sp1, "lan0")
        self.configureOSPF(self.sp2, routerID=self.router_ids[1])
        self.configureOSPFinterface(self.sp2, "lan0")
        time.sleep(60)
        self.verifyOSPFNeighbour(self.sp1)
        self.verifyOSPFNeighbour(self.sp2)
        nepk = self.gmsrest.getAppliancesNepk(self.sp2['name'])
        templateGroup = {
            "name":"Default Template Group","comment":"",
            "templates":[{"name":"routesRedistributeMaps",
                          "valObject":{
                              "options":{"merge":True,"currentMapType":"ospf-out","currentMapName":"redestribute_ospf"},
                              "data":{"maps":{"redestribute_ospf":{
                                  "map_type":"ospf-out","prio":{"1000":{"set":{"metric":"300","action":"permit"},
                                                                        "match":{"src_proto":"local"},
                                                                        "gms_marked":False,"enabled":True}}}}}}}]}
        template = "Default%20Template%20Group"
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % template, templateGroup)

        self.step.genStep("Apply Default template to ecvb2")
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % template, ["routesRedistributeMaps"])
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % nepk,  {"templateIds":["Default Template Group"]})

        self.disableBGP(self.sp2)
        self.disableOSPF(self.sp2, routerID=self.router_ids[1])

        templateGroup = {"name": "Default Template Group", "comment": "",
                         "templates": [{"name": "routesRedistributeMaps","valObject": {"options": {
                             "merge": True, "currentMapType": "ospf-out", "currentMapName": "redestribute_ospf"},
                             "data": {"maps": {"redestribute_ospf": {"map_type": "ospf-out","prio": {"1000": {
                                 "set": {"metric": "300","action": "permit"},"match": {"src_proto": "local"},
                                 "gms_marked": False,"enabled": True},"1010": {
                                 "set": {"ospf_tag": "20","action": "permit"},"match": {"src_proto": "local"},
                                 "gms_marked": False,"enabled": True},
                                 "1020": {"set": {"ospf_tag": "40","metric": "400","action": "permit"},
                                          "match": {"src_proto": "local"},"gms_marked": False,"enabled": True}}}}}}}]}
        template = "Default%20Template%20Group"
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % template, templateGroup)

        self.configureOSPF(self.sp2, routerID=self.router_ids[1])
        self.configureOSPFinterface(self.sp2, "lan0")

        templateGroup = {"name":"Default Template Group","comment":"",
                         "templates":[{"name":"routesRedistributeMaps","valObject":{"options":{
                             "merge":True,"currentMapType":"ospf-out","currentMapName":"redestribute_ospf"},
                             "data":{"maps":{"redestribute_ospf":{"map_type":"ospf-out","prio":{"1000":{"set":{
                                 "metric":"300","action":"permit"},"match":{"src_proto":"local"},"gms_marked":False,
                                 "enabled":True},"1010":{"set":{"ospf_tag":"20","action":"permit"},"match":{
                                 "src_proto":"local"},"gms_marked":False,"enabled":True},"1020":{"set":{
                                 "ospf_tag":"40","metric":"400","action":"permit"},"match":{"src_proto":"local"},
                                 "gms_marked":False,"enabled":True},"1030":{"set":{
                                 "ospf_tag":"600","action":"permit"},"match":{"src_proto":"local"},
                                 "gms_marked":False,"enabled":True}}}}}}}]}
        template = "Default%20Template%20Group"
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % template, templateGroup)

        rtmap_ospf = {"default_rtmap_to_ospf": {"map_type": "ospf-out", "prio": {
            "65505": {"set": {"action": "deny"}, "match": {"src_proto": "local"}, "comment": "", "gms_marked": False,
                      "enabled": True},
            "65515": {"set": {"action": "permit"}, "match": {"src_proto": "subshare"}, "comment": "",
                      "gms_marked": False, "enabled": True},
            "65535": {"set": {"action": "deny"}, "match": {"src_proto": "bgp"}, "comment": "", "gms_marked": False,
                      "enabled": True}}}, "redestribute_ospf": {"map_type": "ospf-out", "prio": {
            "1000": {"set": {"metric": "300", "action": "permit"}, "match": {"src_proto": "local"}, "comment": "",
                     "gms_marked": False, "enabled": True},
            "1001": {"set": {"metric": "300", "action": "permit"}, "match": {"src_proto": "local"}, "comment": "",
                     "gms_marked": False, "enabled": True},
            "1010": {"set": {"ospf_tag": "20", "action": "permit"}, "match": {"src_proto": "local"}, "comment": "",
                     "gms_marked": False, "enabled": True},
            "1020": {"set": {"ospf_tag": "40", "metric": "400", "action": "permit"}, "match": {"src_proto": "local"},
                     "comment": "", "gms_marked": False, "enabled": True},
            "1030": {"set": {"ospf_tag": "600", "action": "permit"}, "match": {"src_proto": "local"}, "comment": "",
                     "gms_marked": False, "enabled": True},
            "10400": {"set": {"ospf_tag": "30", "metric": "450", "action": "permit"}, "match": {"src_proto": "local"},
                      "gms_marked": False, "enabled": True}}}}

        self.def_rtmap_ospf = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sp2)
        ret_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, rtmap_ospf, self.sp2)

        spshell = self.spsession[self.sp2['name']]
        applianceCliToShell(spshell)

        var_log_msgs = spshell.execute('grep -i "An SMS test message for family 0x3d000002" /var/log/messages')
        assert_false(var_log_msgs)

        var_log_msgs = spshell.execute('grep -i "crout_meta_amb_test_failed" /var/log/messages')
        assert_false(var_log_msgs)

        var_log_msgs = spshell.execute('grep -i "Test for 3d000002 failed" /var/log/messages')
        assert_false(var_log_msgs)

        applianceShellToCli(spshell)


    def tearDown(self):
        self.disableBGP(self.sp1)
        self.disableBGP(self.sp2)
        if self.def_rtmap_bgp_in_sp1:
            appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.def_rtmap_bgp_in_sp1, self.sp1)
        if self.def_rtmap_bgp_in_sp2:
            appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.def_rtmap_bgp_in_sp2, self.sp2)
        if self.def_rtmap_ospf:
            appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.def_rtmap_ospf, self.sp2)
        self.disableOSPF(self.sp1, routerID=self.router_ids[0])
        self.disableOSPF(self.sp2, routerID=self.router_ids[1])
        cmd_list = ["conf t",
                    "no router bgp 205",
                    "no router ospf 10",
                    "no router ospf 30",
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list)
        cmd_list = ["conf t",
                    "no router bgp 205",
                    "no router ospf 20",
                    "no router ospf 30",
                    "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list)
        self.disable_vrf()
        spsess = self.spsession[self.sp1['name']]
        spsess.execute("no system router rtr4")
        spsess = self.spsession[self.sp2['name']]
        spsess.execute("no system router rtr4")





