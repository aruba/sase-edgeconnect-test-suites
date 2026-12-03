import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_02_non_default_segment_flow_redirection_with_opt_policy
]
class TestNonDefaultSegmentFLowRedirectionWithOptPolicy(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Testcase to Validate flow redirection type1 asymmetry in non default segment + with boost enabled + user configured optimization policy.
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. Run the setup test case before running this test case.
                2. update non default segment in deployment pages for Appliances A,B,D
                3. configure the vrrp in non default segment
                4. send ssh traffic from TGD to TGA
                5. verify the flows with Non default segment with boost enabled without optimization policy
                6. configure optimization policy rule.
                7. send ssh traffic from TGD to TGA
                8. verify the flows with Non default segment with boost enabled with optimization policy
                9. validate the flow redirection counters
    supported version: 9.4.1
    """
    def init(self):

        self.opt_priority = '10'
        self.map_name = "map1"
        self.default_segment_id = 0
        self.red_segment_id = self.get_segment_id(self.red_segment)
        self.default_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.default_zone)
        self.red_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.default_zone)
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]

        self.expected_flow_details_with_opt_rule = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Priority in Map', 'value': self.opt_priority},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]

        self.opt_rule = {
                self.opt_priority: {
                  "self": str(self.opt_priority),
                  "comment": "",
                  "gms_marked": False,
                  "match": {
                    "0": {
                      "self": 0,
                      "acl": "",
                      "src_vrf": "%s" % self.red_segment_id,
                      "dst_vrf": "%s" % self.red_segment_id,
                      "protocol": "tcp"
                    }
                  },
                  "set": {
                    "0": {
                      "self": 0,
                      "adv_options": {
                        "wan_congestion_control": 2,
                        "wan_window_scale_factor": 8,
                        "slow_lan_threshold": 9,
                        "w2l_buf_max": 4000000,
                        "l2w_buf_max": 4000000,
                        "tcp_coalesce": 1,
                        "tcp_lan_opt": 1,
                        "tcp_rpol_override": 1,
                        "tcp_auto_reset": 0,
                        "tcp_mss_cap": 1,
                        "tcp_ibl": 0,
                        "tcp_e2efin": 1,
                        "tcp_slowlan_winpenalty": 1,
                        "tcp_persistdrop": 120,
                        "tcp_lanside_wsfclamp": 0,
                        "tcp_keepidle": 600,
                        "tcp_keepcnt": 8,
                        "tcp_keepintvl": 30
                      },
                      "header_ena": True,
                      "netmem_mode": 1,
                      "payload_ena": True,
                      "proxy_type": "tcp-only"
                    }
                  }
                }
                }

    def test_02_non_default_segment_flow_redirection_with_opt_policy(self):

        self.init()
        self.step.genStep('update red segment in deployment pages of appliances A, B and D')
        for sp in [self.sps[0],self.sps[1], self.sps[3]]:
            output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            # logger.info(self.output)
            if output["modeIfs"][0]["ifName"] == "lan0":
                output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.red_segment_id
                output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.red_segment_id
                output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.red_segment_default_zone_id
                output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.red_segment_default_zone_id
                appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=sp)
        time.sleep(120)
        self.step.genStep('Remove vrrp on appliance A and B')
        self.removeVRRPByRest(self.sps[0:2])
        self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.red_segment)
        self.configVRRPByRest(self.vrrp_cfg)
        time.sleep(120)
        self.step.genInfo("validate without optimization policy rule expect default rules")
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details))
        self.abortSshLogin(self.tgs[1])
        self.step.genInfo("validate with optimization policy rule")
        self.step.genInfo("add optimization policy rule in appliance A")
        self.addOPTRule(self.opt_rule, self.sps[0])
        self.step.genInfo("get the total pkts before sending traffic")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details_with_opt_rule))
        self.step.genInfo("validate the flow redirection counters")
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        self.abortSshLogin(self.tgs[1])

    def tearDown(self):
        try:
            self.abortSshLogin(self.tgs[1])
            self.step.genStep('update default segment in deployment pages of appliances A, B and D')
            for sp in [self.sps[0],self.sps[1], self.sps[3]]:
                output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
                # logger.info(self.output)
                if output["modeIfs"][0]["ifName"] == "lan0":
                    output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.default_segment_id
                    output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.default_segment_id
                    output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.default_segment_default_zone_id
                    output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.default_segment_default_zone_id
                    appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=sp)
            self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.default_segment)
            self.configVRRPByRest(self.vrrp_cfg)
            self.step.genInfo("remove added optimization policy rule in appliance A")
            self.deleteOPTRule(self.map_name, self.opt_priority, self.sps[0])
            self.step.genStep('Close all tg sessions')
            list(map(lambda x: x.close(), self.tgs))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




