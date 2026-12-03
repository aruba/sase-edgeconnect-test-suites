import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_slaac,
    pytest.mark.test_001_vrf_verify_tunnel_between_static_ipv6_and_static_ipv6
]
class Test001VrfVerifyTunnelBetweenStaticIpv6AndStaticIpv6(SystemVxoaVrfIPv6SlaacTemp, TestCase):
    """
    VXOA-75101: IPV6_TUNNEL: Verify tunnel between IPV6 static IP and IPV6 static IP working

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Set IPv6 static address for ECVA wan1.
        2. Set IPv6 static address for ECVB wan1.
        3. Create BIO.
        4. Apply BIO.
        5. Verify tunnels count on ECVA & ECVB.
        6. Send traffic.
        7. Verify traffic.
    """

    def init(self):
        self.ecva_wan1_ipv6 = self.tb_params['ecva-wan1'].split('/')[0]
        self.ecva_wan1_next_hop = self.tb_params['vr1-g2'].split('/')[0]
        self.ecvb_wan1_ipv6 = self.tb_params['ecvb-wan1'].split('/')[0]
        self.ecvb_wan1_next_hop = self.tb_params['vr2-g2'].split('/')[0]
        self.wan_intf = self.dep_interfaces[1]                              # wan1
        self.version = 6
        self.label = self.drive_data['all_wan_labels'][2]                   # INET1
        self.red_segment_id = self.get_segment_id(self.red_segment)

    def test_001_vrf_verify_tunnel_between_static_ipv6_and_static_ipv6(self):
        self.config_static_ip_on_wan_intf(self.sps[0], self.ecva_wan1_ipv6, self.ecva_wan1_next_hop,
                                          wan_intf=self.wan_intf, version=self.version, label=self.label)
        self.config_static_ip_on_wan_intf(self.sps[1], self.ecvb_wan1_ipv6, self.ecvb_wan1_next_hop,
                                          wan_intf=self.wan_intf, version=self.version, label=self.label)
        time.sleep(60)
        self.createBIO()
        self.applyBIO(sps=self.sps[:2])
        self.step.genStep("Verify 9 tunnels are up on '%s'." % (self.sps[0]['name']))
        self.verifyTunnelsUpCount([self.spsessions[0]], 9, passthroughinclude=True)
        self.step.genStep("Verify 8 tunnels are up on '%s'." % (self.sps[1]['name']))
        self.verifyTunnelsUpCount([self.spsessions[1]], 8, passthroughinclude=True)
        
        exp_tunnel_name_in_ecva_flow = "to_" + self.sps[1]['name'] + "_" + self.label + "-" + self.label
        exp_tunnel_name_in_ecvb_flow = "to_" + self.sps[0]['name'] + "_" + self.label + "-" + self.label
        self.set_config_to_send_traffic_via_underlay_tunnel(self.sps[0], exp_tunnel_name_in_ecva_flow)
        exp_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': exp_tunnel_name_in_ecva_flow},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': exp_tunnel_name_in_ecva_flow},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': exp_tunnel_name_in_ecva_flow},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ipv6},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.flow_dst_ipv6},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': self.red_segment + " (" + str(self.red_segment_id) +")"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': self.red_segment + " (" + str(self.red_segment_id) +")"}]
        exp_flow_details_ecvb = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': exp_tunnel_name_in_ecvb_flow},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': exp_tunnel_name_in_ecvb_flow},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': exp_tunnel_name_in_ecvb_flow},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.flow_src_ipv6},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.flow_dst_ipv6},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': self.red_segment + " (" + str(self.red_segment_id) + ")"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': self.red_segment + " (" + str(self.red_segment_id) + ")"}]

        time.sleep(10)
        self.sendallTraffic(src=self.traffic_src, dst=self.traffic_dst, src_ip=self.flow_src_ipv6,
                            dst_ip=self.flow_dst_ipv6, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ipv6, dst_ip=self.flow_dst_ipv6, sp=self.sps[0], port=0,
                                          multiple_details=True, expected_flow_details=exp_flow_details_ecva))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ipv6, dst_ip=self.flow_dst_ipv6, sp=self.sps[1], port=0,
                                          multiple_details=True, expected_flow_details=exp_flow_details_ecvb))

    def tearDown(self):
        try:
            self.abortTraffic()
            self.resetFlows()
            self.remove_route_policy_rule(self.sps[0], 10)
            self.removeBIO()
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            self.restore_deployment_using_rest(self.sps[1], self.spb_init_org_deployment)
            time.sleep(30)
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
