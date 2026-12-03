import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_slaac,
    pytest.mark.test_011_vrf_verify_tunnel_still_working_after_slaac_server_stopped
]
class Test011VrfVerifyTunnelStillWorkingAfterSlaacServerStopped(SystemVxoaVrfIPv6SlaacTemp, TestCase):
    """
    VXOA-75111: Deployment with SLAAC: Verify tunnel still working after SLACC server stopped.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the ECVA deployment page wan0 interface to get IPv6 SLAAC address.
        2. Modify the ECVB deployment page wan0 interface with static IPv6 address.
        3. Create BIO.
        4. Apply BIO.
        5. Verify tunnels count on ECVA & ECVB.
        6. Send traffic.
        7. Verify traffic.
        8. Stop the SLAAC server
        9. Verify tunnel still working & traffic continues.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[0]             # wan0
        self.version = 6
        self.label = self.drive_data['all_wan_labels'][0]  # MPLS1
        self.wanem_sess = createWanemCliSession(0)
        self.wanem_name = self.wanem_sess.session['name']
        self.ecvb_wan0_ipv6 = self.tb_params['ecvb-wan0'].split('/')[0]
        self.ecvb_wan0_next_hop = self.tb_params['wanem-eth4'].split('/')[0]
        self.red_segment_id = self.get_segment_id(self.red_segment)

    def test_011_vrf_verify_tunnel_still_working_after_slaac_server_stopped(self):
        self.config_slaac_ip_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, label=self.label)
        self.config_static_ip_on_wan_intf(self.sps[1], self.ecvb_wan0_ipv6, self.ecvb_wan0_next_hop,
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
             'value': self.red_segment + " (" + str(self.red_segment_id) + ")"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': self.red_segment + " (" + str(self.red_segment_id) + ")"}]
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

        self.step.genStep("Stopping the SLAAC server")
        self.wanem_sess.execute("systemctl stop radvd")
        radvd_status = self.wanem_sess.execute("systemctl status radvd")
        self.step.genInfo("radvd status on %s is: %s" % (radvd_status, self.wanem_name))
        if " Active: inactive (dead)" not in radvd_status:
            logger.error("Failed to stop radvd on %s" % self.wanem_name)
            sys.exit(1)
        time.sleep(120)
        self.step.genStep("Verify tunnel still working after SLACC server stopped.")
        self.step.genStep("Verify 9 tunnels are up on '%s'." % (self.sps[0]['name']))
        self.verifyTunnelsUpCount([self.spsessions[0]], 9, passthroughinclude=True)
        self.step.genStep("Verify 8 tunnels are up on '%s'." % (self.sps[1]['name']))
        self.verifyTunnelsUpCount([self.spsessions[1]], 8, passthroughinclude=True)

        self.step.genStep("Verify traffic after SLACC server stopped.")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ipv6, dst_ip=self.flow_dst_ipv6, sp=self.sps[0], port=0,
                                          multiple_details=True, expected_flow_details=exp_flow_details_ecva))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ipv6, dst_ip=self.flow_dst_ipv6, sp=self.sps[1], port=0,
                                          multiple_details=True, expected_flow_details=exp_flow_details_ecvb))

    def tearDown(self):
        try:
            self.step.genStep("Starting the SLAAC server")
            self.wanem_sess.execute("systemctl start radvd")
            radvd_status = self.wanem_sess.execute("systemctl status radvd")
            self.step.genInfo("radvd status on %s is: %s" % (radvd_status, self.wanem_name))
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