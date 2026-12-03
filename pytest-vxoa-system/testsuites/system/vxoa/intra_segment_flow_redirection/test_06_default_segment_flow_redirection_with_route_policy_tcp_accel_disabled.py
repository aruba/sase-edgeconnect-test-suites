import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_06_default_segment_flow_redirection_with_route_policy_tcp_accel_disabled
]
class TestDefaultSegmentFLowRedirectionWithRoutePolicyTCPAccelDisabled(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Validate flow redirection interaction with route policies
                Validate flow redirection interaction with route policies with tcp acceleration is disabled
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. setup test case need to be run before running this test case.
                2. disable enforce overlay on appliance A
                3. configure route policy rule and check the flows.
                4. configure optimization policy rule with tcp acceleration disabled.
                5. send ssh traffic from TGD to TGA
                6. verify the flows where flow redirection should not work.
    supported version: 9.4.1
    """
    def init(self):

        self.default_segment_id = 0
        self.opt_priority = '10'
        self.route_priority = '10'
        self.map_name = "map1"
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': self.route_priority},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': self.map_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]

        self.expected_flow_details_with_tcp_accel_disabled = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': self.route_priority},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': self.map_name},
            # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': ""},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Map Name', 'value': self.map_name},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Priority in Map', 'value': self.opt_priority},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'No'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'No'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Info', 'value': 'disabled in Optimization Map'}]


        self.route_rule = {"data": {self.map_name: {"prio": {self.route_priority: {"comment": "","set": {"0": {"down_action": "pass-through","auto_overlay": 0,"drop_ena": False,"auto_ena": True,"passthru_ena": False,"passthru_shape_ena": True,"tun_pri": "","peer": "","auto_mod": "default","auto_prefif": "none"}},"match": {"0": {"src_vrf": str(self.default_segment_id), "dst_vrf": str(self.default_segment_id)}}}},"options": {"activeMap": self.map_name}}}}
        self.opt_rule = {
            self.opt_priority: {
                "self": str(self.opt_priority),
                "comment": "",
                "gms_marked": False,
                "match": {
                    "0": {
                        "self": 0,
                        "acl": "",
                        "src_vrf": "0",
                        "dst_vrf": "0",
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
                        "proxy_type": "none"
                    }
                }
            }
        }

    def test_06_default_segment_flow_redirection_with_route_policy_tcp_accel_disabled(self):

        self.init()
        self.step.genInfo("validate route policy rule with tcp acceleration enabled")
        self.step.genInfo("disable enforce overlay on on Appliance A. if enforce overlay is enabled it will take precedence than route policy.")
        self.allspsessions[0].execute("system enforce-overlay disable")
        self.step.genInfo("add route policy rule in appliance A")
        appliancePostBySp(RestURL.ROUTE_MAPS, self.route_rule, self.sps[0])
        time.sleep(120)
        self.step.genInfo("get the flow counter details before ssh connection")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details))
        self.step.genInfo("get the flow counter details after ssh connection")
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        self.abortSshLogin(self.tgs[1])
        self.step.genInfo("validate route policy rule with tcp acceleration disabled")
        self.step.genInfo("disable tcp acceleration in optimization policy")
        self.step.genInfo("add optimization policy rule in appliance A")
        self.addOPTRule(self.opt_rule, self.sps[0])
        self.step.genInfo("get the flow counter details before ssh connection")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details_with_tcp_accel_disabled))
        self.step.genInfo("get the flow counter details after ssh connection")
        self.verifyFlowRedirection(self.allspsessions[0], 0, 0, pkts)
        self.abortSshLogin(self.tgs[1])

    def tearDown(self):
        try:
            self.abortSshLogin(self.tgs[1])
            self.step.genInfo("remove added optimization and route policy rule in appliance A")
            self.deleteOPTRule(self.map_name, self.opt_priority, self.sps[0])
            self.deleteRouteRule(self.map_name, self.route_priority, self.sps[0])
            self.step.genInfo("enable enforce overlay in appliance A")
            self.allspsessions[0].execute("system enforce-overlay enable")
            self.step.genStep('Close all tg sessions')
            list(map(lambda x: x.close(), self.tgs))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




