import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_04_mcast_replication_as_passthrough_cisco_rp_sp_fhr
]
class Test04McastReplicationAsPassthroughCiscoRpSPFhr(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate multicast stream replication as passthrough, with cisco as RP and SP as FHR
    VXOA-62057 Validate multicast stream replication as passthrough, with cisco as RP and SP as FHR
    Topology:
      (rp) VR1-----ECVA-----tga3 (s)
                    |
                   VR2-----tga2 (r)

    Test Steps:
    * Enable multicast on ECVA and specify VR1's IP as RP
    * Enable multicast on VR1 and make it as RP
    * Enable multicast on VR2 and specify VR1's IP as RP
    * Join multicast group from tga2
    * Verify multicast routes - (*, G) entries
    * Start the multicast traffic from tga3 post shared tree should be established between RP and FHR.
    * Multicast traffic should be delivered as passthrough. Verify 
      that from flow details.

    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[1]['tgsess']

    def verify_flows(self):
        self.flow_count = 1
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecva))

    def test_04_mcast_replication_as_passthrough_cisco_rp_sp_fhr(self):
        self.step.genStep("Create static routes on VR2 to reach (i) PIM RP, which is VR1-G1 and (ii) traffic source")
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        cmd_list = ["conf t", "ip route %s 255.255.255.255 %s" % (self.tb_para['VR1-G1'], self.tb_para['ecva-lan1-ip']),
                    "ip route %s 255.255.255.255 %s" % (self.tb_para['tga3-eth1'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on %s" %self.vr_names[0])
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1" "ip pim sparse-mode",
                "ip pim rp-address %s" % self.tb_para["VR1-G1"]]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on %s" % self.vr_names[1])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_para["VR1-G1"]]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast and VR1-G1 (%s) as rp on %s" %
                          (self.tb_para['VR1-G1'], self.sps[0]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['VR1-G1'], intf_list=["lan0", "lan1", "lan2"])

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[1]['name']))
        self.mcast_grp_join(self.tgs[1]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list)

        # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb

        # Verify flow details
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.expected_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        self.flow_src_ip = self.tb_para['tga3-eth1']
        self.verify_flows()

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['VR1-G1'], intf_list=["lan0", "lan1", "lan2"])
        self.step.genStep("Remove above configured static routes from VR2")
        cmd_list = ["conf t", "ip route %s 255.255.255.255 %s" % (self.tb_para['VR1-G1'], self.tb_para['ecva-lan1-ip']),
                    "ip route %s 255.255.255.255 %s" % (self.tb_para['tga3-eth1'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" %self.vr_names[0])
        cmd_list = ["conf t", "no ip pim rp-address %s" % self.tb_para["VR1-G1"], "interface g1" "no ip pim sparse-mode",
                "no ip multicast-routing distributed", "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" % self.vr_names[1])
        cmd_list = ["conf t", "no ip pim rp-address %s" % self.tb_para["VR1-G1"], "interface g1", "no ip pim sparse-mode",
                "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed", "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)


