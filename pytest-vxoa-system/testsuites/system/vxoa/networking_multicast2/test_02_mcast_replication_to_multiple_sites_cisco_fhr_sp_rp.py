import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_02_mcast_replication_to_multiple_sites_cisco_fhr_sp_rp
]
class Test02McastReplicationToMultipleSitesCiscoFhrSPRp(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate the multicast stream replication to multiple sites with Cisco as FHR and SP as RP
    VXOA-62055 Validate the multicast stream replication to multiple sites with Cisco as FHR and SP as RP
    Topology:
      (s) tga1-----VR1-----ECVA
                            |
                          ECVB-----tgb1 (r)

    Test Steps:
    * Enable multicast on ECVA and ECVB and configure ECVA as RP
    * Enable multicast on VR1
      Note: VR1 is FHR, ECVA is RP and ECVB is LHR
    * Join multicast group from tgb1
    * Verify multicast routes - (*, G) entries
    * Send multicast traffic from tga1
    * Verify multicast routes with traffic on - (S,G) entries
    * Verify flow details
    * Verify packet counters

    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[0]['tgsess']
        self.traffic_dst_sess = self.tgs[3]['tgsess']

    def verify_flows(self):
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.flow_count = 1
        self.flow_index = 0
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                  multiple_details=True, expected_flow_details=self.expected_flow_details_ecva))
        self.step.genStep("Verify flow details on %s" % self.sps[1]['name'])
        self.flow_count = 2
        self.flow_index = 0
        if not self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                     multiple_details=True,
                                     expected_flow_details=self.expected_flow_details_ecvb_1):
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True,
                                      expected_flow_details=self.expected_flow_details_ecvb_1))
            self.flow_index = 0
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True,
                                      expected_flow_details=self.expected_flow_details_ecvb_2))
        else:
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True,
                                      expected_flow_details=self.expected_flow_details_ecvb_2))

    def test_02_mcast_replication_to_multiple_sites_cisco_fhr_sp_rp(self):
        nw_vr1_tga1 = self.derive_nw_from_ip_mask(str(self.tb_para['VR1-G2']), 24)
        self.step.genStep("Create static route on %s for tga1" % self.sps[0]['name'])
        self.create_static_route(self.sps[0], subnet=nw_vr1_tga1, vrf="None",
                                 nhop=self.tb_para['VR1-G1'], interface=self.interfaces[self.sps[0]['name']][0])
        self.step.genStep("Create static route on VR1 to reach PIM RP on ECVA")
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        cmd_list = ["conf t", "ip route %s 255.255.255.255 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan0-ip']), "end", "write"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Configure G2 on VR1 as PIM register-source")
        cmd_list = ["conf t", "ip pim register-source G2", "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on %s" % self.vr_names[0])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"]]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list = cmd_list)
        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on %s and %s" %
                          (self.tb_para['ecva-lan2-ip'], self.sps[0]['name'], self.sps[1]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[0]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga1-eth1'], 'inIntf': 'lan0', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga1-eth1'] , 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb

        # Verify flow details
        self.expected_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[0]['name']][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        self.expected_flow_details_ecvb_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction','value': 'Inbound'}]
        self.expected_flow_details_ecvb_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction','value': 'Inbound'}]
        self.flow_src_ip = self.tb_para['tga1-eth1']
        self.verify_flows()

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.step.genStep("Delete above created static route from %s" % self.sps[0]['name'])
        self.delete_static_routes(self.sps[0])
        self.step.genStep("Delete above created static route from VR1")
        cmd_list = ["conf t",
                    "no ip route %s 255.255.255.255 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan0-ip']),
                    "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Remove G2 on VR1 as PIM register-source")
        cmd_list = ["conf t", "no ip pim register-source G2", "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" % self.vr_names[0])
        cmd_list = ["conf t", "no ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"], "interface g1", "no ip pim sparse-mode",
                "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)

