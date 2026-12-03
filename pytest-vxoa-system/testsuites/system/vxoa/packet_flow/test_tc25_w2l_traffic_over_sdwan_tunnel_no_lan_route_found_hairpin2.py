import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_w2l,
    pytest.mark.test_tc25_w2l_traffic_over_sdwan_tunnel_no_lan_route_found_hairpin2
]
class TestTc25W2LTrafficOverSdwanTunNoLanRouteFoundHairpin2(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68981: Send the packet through 3rd party tunnel. Source zone is identified from passthrough tunnel interface zone.
    If BIO to lan zone is permitted send the packet through lan interface’s passthrough tunnel. Else drop the packet.
    27.	Send the packet through SD-WAN tunnel and make sure that there is no route found on LAN interface.
    Configure the subnet as internal subnet and make sure that the route is not found for the peer.
    Check that the packet takes the best route and sent through passthrough tunnel if zone policy is permitted.
    Verify that the flow is hairpin2 flow
    Testplan tc no: 26, 27
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Update default firewall mode for all interface on ecva1
    3. Create and apply BIO to ecva1,ecvb,ecvc and ecvb with HUB(ecva1)
    4. add static default route point to tgc1-eth1
    5. Add security policy to permit from default to untrust zone traffic
    6. Add security policy to permit from untrust to default zone traffic
    7. Verify the ping traffic from tgb1 to tgc1, it should be successful
    8. tc27 verification is pending so commented it
    9. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_w2l
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  # lan0
        self.zones = [self.trust_zone]

    def test_tc25_w2l_traffic_over_sdwan_tunnel_no_lan_route_found_hairpin2(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.zones[0]])
        self.step.genStep("Create a BIO and Apply")
        data = {
            "name": self.BIO1,
            "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []},
            'zoneId': self.untrust_zone_id,
            'overlayFallbackOption': '1',
            'match': {
                "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
            "wanPorts": {"primary": [self.MPLS1], "backup": [], "multiCrossConnect": {}, "secondary": []},
            "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                               "localBreakout": {"primary": [], "backup": []}}
        }
        self.createBIO(BIOdetail=data)
        self.applyOverlayWithHub(sps=[self.sp1, self.sp3, self.sp4], bio=self.BIO1, hub_nepk=self.nepk1)
        data1 = {"prefix": {"0.0.0.0/0": {
            "nhop": {self.tb_params['tgc1-eth1']: {"interface": {self.dep_interfaces[3]: {"dir": "ANY", "metric": 40}}}}}}}
        self.addSubnets(self.sp4, data=data1)

        self.addSecurityPolicy(self.sp3, src_zone='Default', dst_zone=self.untrust_zone, action="allow", priority='10')
        self.addSecurityPolicy(self.sp4, src_zone=self.untrust_zone, dst_zone='Default', action="allow", priority='10')

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_dst1, dst=self.traffic_dst3, src_ip=self.flow_dst_ip1,
                            dst_ip=self.flow_dst_ip3, ping=True, tcp_ports=[], udp_ports=[])

        src_zone = "Default (0)"
        dst_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        map_name = "Default to {} (0_{})".format(self.untrust_zone, self.untrust_zone_id)
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp3, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp1))

        src_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        dst_zone = "Default (0)"
        map_name = "{} to Default ({}_0)".format(self.untrust_zone, self.untrust_zone_id)
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.Catchall)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp4, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp2))

        src_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        dst_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Checked by hairpin flow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.Catchall)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'Bonded Tunnel'},
            # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN1'}]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp3))

        self.flow_index = 1
        src_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        dst_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        expected_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.Catchall)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvc_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvc_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'wan0'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ol_ecvc_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN2'}]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_dst_ip1, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp4))

        # self.abortTraffic()
        # self.resetFlows()
        # self.enableSubnetSharing(sps=[self.sp4], add_local_lan=False, add_local_wan=False)
        # self.step.genStep("Verify that traffic flows after adding security policy")
        # time.sleep(30)
        # self.sendallTraffic(src=self.traffic_dst1, dst=self.traffic_dst3, src_ip=self.flow_dst_ip1,
        #                     dst_ip=self.flow_dst_ip3, ping=True, tcp_ports=[], udp_ports=[])

    def after(self):
        self.enableSubnetSharing(sps=[self.sp4], add_local_lan=True, add_local_wan=True)
        self.deleteSecurityPolicyMap(self.sp3)
        self.deleteSecurityPolicyMap(self.sp4)
        self.removeBIO()
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        data2 = ["no subnet 0.0.0.0/0 segment Default nexthop {} interface {}".format(self.tb_params['tgc1-eth1'],
                                                                                     self.dep_interfaces[3])]
        self.delSubnets(self.allspsessions[3], data=data2)
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepk1, {"id": self.nepk1, "networkRole": 0})
