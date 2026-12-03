import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_05_mcast_replication_as_passthrough_cisco_fhr_sp_rp
]
class Test05McastReplicationAsPassthroughCiscoFhrSPRp(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate multicast stream replication as passthrough, with cisco as FHR and SP as RP
    VXOA-62058 Validate multicast stream replication as passthrough, with cisco as FHR and SP as RP
    Topology:
       (s) tga1-----VR1-----ECVA (rp)
                             |
                            VR2-----tga2 (r)

    Test Steps:
    * Enable multicast on ECVA and specify it's IP as RP
    * Enable multicast on VR1 and VR2 and specify ECVA IP as RP
    * Join multicast group <redacted-ip> from tga2
    * Verify multicast routes - (*, G) entries
    * Start the multicast traffic from tga1 post shared tree should
      be established between RP and FHR.
    * Multicast traffic should be delivered as passthrough. Verify
      that from flow details.

    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[0]['tgsess']
        self.traffic_dst_sess = self.tgs[1]['tgsess']

    def verify_flows(self):
        self.flow_count = 1
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecva))

    def test_05_mcast_replication_as_passthrough_cisco_fhr_sp_rp(self):
        nw_vr1_tga1 = self.derive_nw_from_ip_mask(str(self.tb_para['VR1-G2']), 24)
        self.step.genStep("Create static route on %s for tga1" % self.sps[0]['name'])
        self.create_static_route(self.sps[0], subnet=nw_vr1_tga1, vrf="None",
                                 nhop=self.tb_para['VR1-G1'], interface=self.interfaces[self.sps[0]['name']][0])
        self.step.genStep("Create static routes on VR2 to reach (i) PIM RP, which is ECVA-lan0 and (ii) traffic source which is tga1")
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        cmd_list = ["conf t", ("ip route %s 255.255.255.255 %s") % (self.tb_para['ecva-lan0-ip'], self.tb_para['ecva-lan1-ip']),
                    ("ip route %s 255.255.255.255 %s") % (self.tb_para['tga1-eth1'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)

        self.step.genStep("Enable multicast routing and configure rp on %s" % self.vr_names[0])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_para["ecva-lan0-ip"]]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on %s" % self.vr_names[1])
        cmd_ist = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_para["ecva-lan0-ip"]]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast and ecva-lan0-ip (%s) as rp on %s" %
                          (self.tb_para['ecva-lan0-ip'], self.sps[0]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan0-ip'], intf_list=["lan0", "lan1"])

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[1]['name']))
        self.mcast_grp_join(self.tgs[1]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list)

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[0]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga1-eth1'], 'inIntf': 'lan0', 'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list)

        # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb

        # Verify flow details
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.expected_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "Passthrough_lan0"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        self.flow_src_ip = self.tb_para['tga1-eth1']
        self.verify_flows()

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan0-ip'], intf_list=["lan0", "lan1"])
        self.step.genStep("Remove above created static routes from VR2")
        cmd_list = ["conf t", ("no ip route %s 255.255.255.255 %s") % (self.tb_para['ecva-lan0-ip'], self.tb_para['ecva-lan1-ip']),
                    ("no ip route %s 255.255.255.255 %s") % (self.tb_para['tga1-eth1'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" % self.vr_names[0])
        cmd_list = ["conf t", "no ip pim rp-address %s" % self.tb_para["ecva-lan0-ip"], "interface g1", "no ip pim sparse-mode",
                "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed", "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" % self.vr_names[1])
        cmd_ist = ["conf t", "no ip pim rp-address %s" % self.tb_para["ecva-lan0-ip"], "interface g1", "no ip pim sparse-mode",
                   "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed", "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)



