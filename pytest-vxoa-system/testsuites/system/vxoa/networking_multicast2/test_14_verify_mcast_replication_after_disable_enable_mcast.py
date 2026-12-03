import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_14_verify_mcast_replication_after_disable_enable_mcast
]
class Test14VerifyMcastReplicationAfterDisableEnableMcast(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate multicast flow replication post disabling and enabling of multicast
    VXOA-62067 Validate multicast flow replication post disabling and enabling of multicast
    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[1]['tgsess']
        # There is one traffic_dst: self.tgs[3]

    def verify_flows(self):
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.flow_count = 2
        self.flow_index = 0
        if not self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                    multiple_details=True, expected_flow_details=self.expected_flow_details_ecva_1):
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecva_1))
            self.flow_index = 0
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecva_2))
        else:
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecva_2))

        self.step.genStep("Verify flow details on %s" % self.sps[1]['name'])
        self.flow_count = 2
        self.flow_index = 0
        if not self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                    multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_1):
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_1))
            self.flow_index = 0
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_2))
        else:
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_2))

    def test_14_verify_mcast_replication_after_disable_enable_mcast(self):
        self.step.genStep("Create static routes on VR2 to reach PIM RP, which is ecva-lan2-ip")
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        cmd_list = ["conf t", "ip route %s 255.255.255.0 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on %s" % self.vr_names[1])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"]]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on %s and %s" % (self.tb_para["ecva-lan2-ip"],
                                                                        self.sps[0]['name'], self.sps[1]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan1", "lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan0", "wan0"])
        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[1]['name']))
        self.mcast_grp_join(self.tgs[1]['tgsess'], self.mcast_group)
        time.sleep(60)

        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                      {'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        self.step.genStep("Start multicast stream from %s for group %s" % (self.tgs[2]['name'], self.mcast_group))
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        time.sleep(10)

        for action in ["", "Disable_Enable_Mcast"]:
            if action == "Disable_Enable_Mcast":
                self.step.genStep("Disable/Enable Multicast on appliances")
                self.disable_enable_mcast(sps=self.sps)
            self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
            route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                          {'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'},
                          {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                           'outIntfList': 'pim1'},
                          {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                           'outIntfList': 'lan1'}]
            self.verify_mcast_routes(self.sps[0], route_list)
            self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
            route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                          {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0',
                           'outIntfList': 'lan0'}]
            self.verify_mcast_routes(self.sps[1], route_list)

            # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb

            # Verify flow details
            self.expected_flow_details_ecva_1 = [
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
                #{'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "Passthrough_lan0"},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"}]
            self.expected_flow_details_ecva_2 = [
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[0]['name']][2]},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""}]
            self.expected_flow_details_ecvb_1 = [
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"}]
            self.expected_flow_details_ecvb_2 = [
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""}]
            self.flow_src_ip = self.tb_para['tga3-eth1']
            self.verify_flows()

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.step.genInfo("There are two traffic destinations, need to stop other one as well")
        self.tgs[3]['tgsess'].execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan1", "lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.step.genStep("Delete above created static route on VR2")
        cmd_list = ["conf t", "no ip route %s 255.255.255.0 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" % self.vr_names[1])
        cmd_list = ["conf t", "no ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"], "interface g1", "no ip pim sparse-mode",
                "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed", "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)

