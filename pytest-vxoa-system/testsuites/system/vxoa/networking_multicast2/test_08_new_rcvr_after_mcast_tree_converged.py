import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_08_new_rcvr_after_mcast_tree_converged
]
class Test08NewRcvrAfterMcastTreeConverged(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate joining of new receiver post multicast trees are converged
    VXOA-62061 Validate joining of new receiver post multicast trees are converged
    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[1]['tgsess']
        # There are three more traffic destinations: self.tgs[0], self.tgs[3], self.tgs[4]

    def verify_flows(self, sp, flow_count, flow_detail_list):
        flow_index_list = [i for i in range(flow_count)]
        for flow_detail in flow_detail_list:
            flow_found = False
            for self.flow_index in flow_index_list:
                if self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=sp, port=5001,
                                    multiple_details=True, expected_flow_details=flow_detail):
                    flow_index_list.remove(self.flow_index)
                    flow_found = True
                    break
            assert_true(flow_found, "Following flow not found:\n%s" % flow_detail)

    def test_08_new_rcvr_after_mcast_tree_converged(self):
        self.step.genStep("Create static routes on VR1 to reach PIM RP, which is ecva-lan2-ip")
        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        cmd_list = ["conf t", "ip route %s 255.255.255.255 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan0-ip']), "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Create static routes on VR2 to reach PIM RP, which is ecva-lan2-ip")
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        cmd_list = ["conf t", "ip route %s 255.255.255.255 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on VR1(%s)" % self.vr_names[0])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"]]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast routing and configure rp on VR2(%s)" % self.vr_names[1])
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on %s, %s, and %s" % (self.tb_para["ecva-lan2-ip"],
                                                self.sps[0]['name'], self.sps[1]['name'], self.sps[2]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan0", "lan1", "lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan0", "wan0"])
        self.config_multicast(sp=self.sps[2], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan0", "wan0"])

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

        self.step.genStep("Start multicast stream from TGA3(%s) for group %s" % (self.tgs[2]['name'], self.mcast_group))
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.step.genStep("Verify multicast routes on ECVA(%s) after starting multicast stream" % self.sps[0]['name'])
        route_list_ecva = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                           {'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'},
                           {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                            'outIntfList': 'pim1'},
                           {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                            'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list_ecva)
        self.step.genStep("Verify multicast routes on ECVB(%s) after starting multicast stream" % self.sps[1]['name'])
        route_list_ecvb = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                           {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0',
                            'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list_ecvb)

        # Verify flow details
        self.step.genStep("Verify flow details on ECVA(%s)" % self.sps[0]['name'])
        # For the fabric flow to ECVB
        expected_flow_details_ecva_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[0]['name']][2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        # For the passthrough flow to VR2/tga2
        expected_flow_details_ecva_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        self.flow_src_ip = self.tb_para['tga3-eth1']
        self.verify_flows(self.sps[0], 2, [expected_flow_details_ecva_1, expected_flow_details_ecva_2])

        self.step.genStep("Verify flow details on ECVB(%s)" % self.sps[1]['name'])
        # Flow on ECVB which is consumed
        expected_flow_details_ecvb_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        # Flow on ECVB which is put on lan/egress
        expected_flow_details_ecvb_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        self.verify_flows(self.sps[1], 2, [expected_flow_details_ecvb_1, expected_flow_details_ecvb_2])

        self.step.genStep("Join multicast group %s from new receiver TGA1(%s)" % (self.mcast_group, self.tgs[0]['name']))
        self.mcast_grp_join(self.tgs[0]['tgsess'], self.mcast_group)
        self.step.genStep("Join multicast group %s from new receiver TGC1(%s)" % (self.mcast_group, self.tgs[4]['name']))
        self.mcast_grp_join(self.tgs[4]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on ECVA(%s) after new receivers joined" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                      {'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'},
                      {'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan0'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                       'outIntfList': 'pim1'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                       'outIntfList': 'lan1'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                       'outIntfList': 'lan0'}
                      ]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on ECVB(%s) after new receivers joined" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0',
                       'outIntfList': 'lan0'}
                      ]
        self.verify_mcast_routes(self.sps[1], route_list)
        self.step.genStep("Verify multicast routes on ECVC(%s) after new receivers joined" % self.sps[2]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0',
                       'outIntfList': 'lan0'}
                      ]
        self.verify_mcast_routes(self.sps[2], route_list)

        self.step.genStep("Verify flow details on ECVA(%s)" % self.sps[0]['name'])
        # For the fabric flow to ECVC for the new joiner tgc1
        expected_flow_details_ecva_3 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[0]['name']][2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[2]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        # For the passthrough flow to new joiner VR1/tga1, which same as VR2/tga2 flow
        expected_flow_details_ecva_4 = expected_flow_details_ecva_2
        self.verify_flows(self.sps[0], 4, [expected_flow_details_ecva_1, expected_flow_details_ecva_2,
                                  expected_flow_details_ecva_3, expected_flow_details_ecva_4])
        self.step.genStep("Verify flow details on ECVB(%s)" % self.sps[1]['name'])
        self.verify_flows(self.sps[1], 2, [expected_flow_details_ecvb_1, expected_flow_details_ecvb_2])

        self.step.genStep("Verify flow details on ECVC(%s)" % self.sps[2]['name'])
        expected_flow_details_ecvc_1 = expected_flow_details_ecvb_1
        expected_flow_details_ecvc_2 = expected_flow_details_ecvb_2
        self.verify_flows(self.sps[2], 2, [expected_flow_details_ecvc_1, expected_flow_details_ecvc_2])

    def tearDown(self):
        self.step.genStep("Stop traffic stream on src tg and igmp join on receiver tg")
        self.abortTraffic()
        self.step.genInfo("There are three more traffic destinations, stopping the other one as well")
        self.tgs[0]['tgsess'].execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        self.tgs[3]['tgsess'].execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        self.tgs[4]['tgsess'].execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan1", "lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.step.genStep("Delete above created static route on VR1")
        cmd_list = ["conf t", "no ip route %s 255.255.255.0 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan0-ip']), "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Delete above created static route on VR2")
        cmd_list = ["conf t", "no ip route %s 255.255.255.0 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s and %s" % (self.vr_names[0], self.vr_names[1]))
        cmd_list = ["conf t", "no ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"], "interface g1", "no ip pim sparse-mode",
                "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed", "end"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)


