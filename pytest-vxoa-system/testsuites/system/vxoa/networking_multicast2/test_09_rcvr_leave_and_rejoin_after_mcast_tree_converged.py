import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_09_rcvr_leave_and_rejoin_after_mcast_tree_converged
]
class Test09RcvrLeaveAndRejoinAfterMcastTreeConverged(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate leaving and rejoining of a receiver post multicast trees are converged
    VXOA-62062 Validate leaving and rejoining of a receiver post multicast trees are converged
    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[1]['tgsess']
        # There is one more traffic_dst / receiver: self.tgs[3]

    def verify_flows(self):
        self.step.genStep("Verify flow details on ECVA(%s)" % self.sps[0]['name'])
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

        self.step.genStep("Verify flow details on ECVB(%s)" % self.sps[1]['name'])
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

    def test_09_rcvr_leave_and_rejoin_after_mcast_tree_converged(self):
        self.step.genStep("Create static routes on VR2 to reach PIM RP, which is ecva-lan2-ip")
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        cmd_list = ["conf t", "ip route %s 255.255.255.255 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on VR2(%s)" % self.vr_names[1])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"]]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on ECVA(%s) and ECVB(%s)" % (self.tb_para["ecva-lan2-ip"],
                                                                self.sps[0]['name'], self.sps[1]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan1", "lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan0", "wan0"])
        self.step.genStep("Join multicast group %s from TGB1(%s)" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        self.step.genStep("Join multicast group %s from TGA2(%s)" % (self.mcast_group, self.tgs[1]['name']))
        self.mcast_grp_join(self.tgs[1]['tgsess'], self.mcast_group)
        time.sleep(60)

        self.step.genStep("Verify multicast routes on ECVA(%s) before starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                      {'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on ECVb(%s) before starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        self.step.genStep("Start multicast stream from TGA3(%s) for group %s" % (self.tgs[2]['name'], self.mcast_group))
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        route_list_ecva = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                      {'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                       'outIntfList': 'pim1'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                       'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list_ecva)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
        route_list_ecvb = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0',
                       'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list_ecvb)

        # Verify flow details
        self.flow_src_ip = self.tb_para['tga3-eth1']
        # For the fabric flow to ECVB
        self.expected_flow_details_ecva_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[0]['name']][2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        # For the passthrough flow to VR2/tga2
        self.expected_flow_details_ecva_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        # Flow on ECVB which is put on lan/egress
        self.expected_flow_details_ecvb_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        # Flow on ECVB which is consumed
        self.expected_flow_details_ecvb_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        self.verify_flows()

        self.step.genStep("Leave multicast group %s from TGB1(%s)" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_leave(self.tgs[3]['tgsess'])
        self.step.genStep("Leave multicast group %s from TGA2(%s)" % (self.mcast_group, self.tgs[1]['name']))
        self.mcast_grp_leave(self.tgs[1]['tgsess'])
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s after receivers left" % self.sps[0]['name'])
        self.verify_mcast_routes(self.sps[0], route_list_ecva, status="absence", iterations=30, interval=10)
        self.step.genStep("Verify multicast routes on ECVB(%s) after receiver left" % self.sps[1]['name'])
        self.verify_mcast_routes(self.sps[1], route_list_ecvb, status="absence", iterations=30, interval=10)
        self.step.genStep("Again join multicast group %s from %s" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        self.step.genStep("Again join multicast group %s from %s" % (self.mcast_group, self.tgs[1]['name']))
        self.mcast_grp_join(self.tgs[1]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s after receiver rejoin" % self.sps[0]['name'])
        self.verify_mcast_routes(self.sps[0], route_list_ecva)
        self.step.genStep("Verify multicast routes on %s after receiver rejoin" % self.sps[1]['name'])
        self.verify_mcast_routes(self.sps[1], route_list_ecvb)
        self.step.genStep("Verify flow details on %s after receiver leave & rejoin" % self.sps[0]['name'])
        self.verify_flows()

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.step.genInfo("There are two traffic destinations, need to stop other one as well")
        self.tgs[3]['tgsess'].execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan1", "lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.step.genStep("Delete above created static route on VR2")
        cmd_list = ["conf t", "no ip route %s 255.255.255.255 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" % self.vr_names[1])
        cmd_list = ["conf t", "no ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"], "interface g1", "no ip pim sparse-mode",
                "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed", "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
