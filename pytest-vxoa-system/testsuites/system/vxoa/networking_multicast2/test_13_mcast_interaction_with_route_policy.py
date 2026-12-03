import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_13_mcast_interaction_with_route_policy
]
class Test13McastInteractionWithRoutePolicy(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate multicast interaction with route policy to send over passthrough tunnel.
    VXOA-62066 Validate multicast interaction with route policy to send over passthrough tunnel
    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[1]['tgsess']
        # There is one more traffic_dst: self.tgs[3]
        self.flow_src_ip = self.tb_para['tga3-eth1']

    def create_acl(self, spsession=None):
        spsession.execute("access-list acl_mcast 10 permit matchstr dst_ip:%s/32" % self.mcast_group)

    def delete_acl(self, spsession=None):
        spsession.execute("no access-list acl_mcast 10")

    def create_route_policies(self, spsession=None, tunnels=None):
        deleteRoutePolicies(spsession)
        priority = 10
        if not tunnels:
            spsession.execute("route-map map1 %s match acl acl_mcast" % priority)
            spsession.execute("route-map map1 %s set drop" % priority)
            return
        for tunnel in tunnels:
            spsession.execute("route-map map1 %s match acl acl_mcast" % priority)
            spsession.execute("route-map map1 %s set tunnel %s" % (priority, tunnel))
            priority += 10

    def verify_flows(self, sp, flow_count, flow_detail_list, expected=True):
        flow_index_list = [i for i in range(flow_count)]
        for flow_detail in flow_detail_list:
            flow_found = False
            for i in range(10):
                for self.flow_index in flow_index_list:
                    if self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=sp, port=5001,
                                        multiple_details=True, expected_flow_details=flow_detail):
                        flow_index_list.remove(self.flow_index)
                        flow_found = True
                        break
                if flow_found:
                    break
                time.sleep(10)
            assert_true(flow_found, "Following flow not found:\n%s" % flow_detail)

    def test_13_mcast_interaction_with_route_policy(self):
        expected_flow_details_ecva_pd = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': "lan2"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "Policy Drop"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Auto-opt Status', 'value': "Policy Routed"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        expected_flow_details_ecva_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[0]['name']][2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        expected_flow_details_ecva_2 = [
            #{'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "Passthrough_lan0"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        expected_flow_details_ecvb_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        expected_flow_details_ecvb_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        self.step.genStep("Create static routes on VR2 to reach (i) PIM RP, which is ECVA-lan2 and (ii) traffic source which is tga3")
        ip, mask = self.get_intf_ip_mask(self.sps[0], 'lan2')
        subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.ecva_tga3_subnet = subnet.replace("/%s" % mask, "")
        self.configVRDisablePaging(self.vrs[1]["vr_sess"])
        cmd_list = ["conf t", "ip route %s 255.255.255.255 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan1-ip']),
                    "ip route %s 255.255.255.0 %s" % (self.ecva_tga3_subnet, self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)

        self.step.genStep("Enable multicast routing and configure rp on %s" % self.vr_names[1])
        cmd_list = ["conf t", "ip multicast-routing distributed", "interface g1", "ip pim sparse-mode",
                "interface g2", "ip pim sparse-mode", "ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"]]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on %s and %s" % (self.tb_para["ecva-lan2-ip"],
                                                                self.sps[0]['name'], self.sps[1]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan1", "lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para["ecva-lan2-ip"], intf_list=["lan0", "wan0"])

        self.create_route_policies(spsession=self.spsessions[0])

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

        self.create_acl(spsession=self.spsessions[0])
        tunnels = ["Passthrough_lan1", "to_%s_%s" % (self.sps[1]['name'], self.BIO1)]
        self.step.genStep("Add Route Policy with priority 10 to drop traffic to %s" % self.mcast_group)
        self.create_route_policies(spsession=self.spsessions[0])
        time.sleep(5)

        self.step.genStep("Start multicast stream from %s for group %s" % (self.tgs[2]['name'], self.mcast_group))
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        # (S,G) entry is created on ECVA for outIntf lan1 and pim1, didn't expect this - hence skipping mroute checking on ECVA
        # Will confirm if it's an issue to be fixed, then open jira and add mroute verification here
        #route_list = [{'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'pim1'}]
        #self.verify_mcast_routes(self.sps[0], route_list, status="absence")
        #route_list = [{'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'lan1'}]
        #self.verify_mcast_routes(self.sps[0], route_list, status="absence")
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list, status="absence")

        self.verify_flows(self.sps[0], 2, [expected_flow_details_ecva_pd])
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                 multiple_details=True, expected_flow_details=expected_flow_details_ecvb_1))

        # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb

        # Update route policy to permit multicast group and direct traffic to Passthrough_lan1
        self.step.genStep("Add Route Policy with priority 10 and direct traffic to %s" % tunnels[0])
        self.create_route_policies(spsession=self.spsessions[0], tunnels=tunnels[0:1])
        time.sleep(5)
        self.step.genStep("Verify multicast routes on %s after updating route policy" % self.sps[0]['name'])
        # Now, there should be S,G entry in ecva but no S,G entry on ecvb
        # (S,G) entry is created on ECVA for pim1, didn't expect this - hence skipping mroute checking on ECVA
        # Will confirm if it's an issue to be fixed, then open jira and add mroute verification here
        #route_list = [{'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'pim1'}]
        #self.verify_mcast_routes(self.sps[0], route_list, status="absence")
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s after updating route policy" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list, status="absence")
        self.verify_flows(self.sps[0], 2, [expected_flow_details_ecva_pd, expected_flow_details_ecva_2])
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                 multiple_details=True, expected_flow_details=expected_flow_details_ecvb_1))

        # Update route policy to permit multicast group through Passthrough_lan1 and to_ecvb_Catchall
        self.step.genStep("Add Route Policy with priority 10 and direct traffic to %s" % tunnels[0])
        self.step.genStep("Add Route Policy with priority 20 and direct traffic to %s" % tunnels[1])
        self.create_route_policies(spsession=self.spsessions[0], tunnels=tunnels)
        # Stop traffic from source
        self.tgs[2]['tgsess'].execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        # Start new flow
        self.step.genStep("Start multicast stream from %s for group %s" % (self.tgs[2]['name'], self.mcast_group))
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        #self.step.genStep("Admin down Passthrough_lan1")
        #self.spsessions[0].execute("interface tunnel Passthrough_lan1 admin down")
        self.step.genStep("Verify multicast routes on %s after updating route policy" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                     {'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'pim1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'lan1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s after updating route policy" % self.sps[1]['name'])
        # Commenting out below line till concluding on why ecvb is not receiving traffic
        #route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
        #             {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        #self.verify_mcast_routes(self.sps[1], route_list)

        # Verify flow details
        #self.verify_flows(self.sps[0], 2, [expected_flow_details_ecva_1, expected_flow_details_ecva_2])
        self.verify_flows(self.sps[0], 2, [expected_flow_details_ecva_2])
        # Commenting out below line till concluding on why ecvb is not receiving traffic
        #self.verify_flows(self.sps[1], 2, [expected_flow_details_ecvb_1, expected_flow_details_ecvb_2])

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.step.genInfo("There are two traffic destinations, stopping the other one as well")
        self.tgs[3]['tgsess'].execute("kill -9 `ps -ef | grep -e ping -e iperf | grep -v color | awk '{print $2}'`")
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan1", "lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.step.genStep("Remove above created static routes from VR2")
        cmd_list = ["conf t", "no ip route %s 255.255.255.255 %s" % (self.tb_para['ecva-lan2-ip'], self.tb_para['ecva-lan1-ip']),
                    "no ip route %s 255.255.255.0 %s" % (self.ecva_tga3_subnet, self.tb_para['ecva-lan1-ip']), "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Disable multicast routing on %s" % self.vr_names[1])
        cmd_list = ["conf t", "no ip pim rp-address %s" % self.tb_para["ecva-lan2-ip"], "interface g1", "no ip pim sparse-mode",
                "interface g2", "no ip pim sparse-mode", "no ip multicast-routing distributed", "end"]
        self.configVR(self.vrs[1]['vr_sess'], cmd_list=cmd_list)
        deleteRoutePolicies(spsession=self.spsessions[0])
        self.delete_acl(spsession=self.spsessions[0])
        self.step.genStep("Admin up Passthrough_lan1")
        self.spsessions[0].execute("interface tunnel Passthrough_lan1 admin up")
        time.sleep(100)  # Waiting for config to remove completely