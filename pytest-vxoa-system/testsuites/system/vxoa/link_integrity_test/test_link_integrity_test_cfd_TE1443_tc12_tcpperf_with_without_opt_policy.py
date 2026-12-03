import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.link_integrity_test,
    pytest.mark.test_link_integrity_test_cfd_TE1443_tc12_tcpperf_with_without_opt_policy
]
class TestLinkIntegrityTestCFDTE1443TC12WithWithoutOptPolicy(SystemVxoaLinkIntigrityTesttemp, TestCase):
    """

    VXOA-80409: CFD automation: VXOA-79702 Link integrity test showing incorrect BW in Real time graphs Orch 9.5.X
    author:gboga
    """
    def init(self):
        self.app1, self.app2 = self.appliance_nepks
        self.underlay_tunnel_wan1 = self.drive_data['wan_labels'][1]  # INET1
        self.tunnel_ids = self.get_tunnel_ids(self.underlay_tunnel_wan1)
        self.iperf_port = 5001
        self.appa_ip = self.tb_params["ecva-wan1-ip"]   #'<redacted-ip>'
        self.appb_ip = self.tb_params["ecvb-wan1-ip"]   #"<redacted-ip>"
        self.cur_deployment_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sp1)
        self.opt_priority = '10'
        self.map_name = "map1"
        self.opt_rule = {
            self.opt_priority: {
                "self": str(self.opt_priority),
                "comment": "",
                "gms_marked": False,
                "match": {
                    "0": {
                        "self": 0,
                        "acl": "",
                        "protocol": "udp",
                        "either_port": "5001"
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

    def addOPTRule(self, opt_rule, sp):

        opt_orig_data = applianceGetBySp(RestURL.OPTIMIZATION_MAPS, sp)
        data = copy.deepcopy(opt_orig_data)
        for priority in opt_rule:
            data["data"]["map1"]["prio"][priority] = self.opt_rule[priority]
        appliancePostBySp(RestURL.OPTIMIZATION_MAPS, data, sp)
        time.sleep(60)

    def deleteOPTRule(self, map, priority, sp):

        data = {
            map: {
                priority: ""
            }
        }
        appliancePostBySp(RestURL.OPTIMIZATION_MAP_DELETE, data, sp)

    def test_link_integrity_test_cfd_TE1443_tc12_tcpperf_with_without_opt_policy(self):

        tunnel_names = self.get_tunnel_name(self.underlay_tunnel_wan1)
        tunnel_name_a = tunnel_names[self.app1]
        tunnel_name_b = tunnel_names[self.app2]
        self.step.genInfo("tunnel_name_a: %s tunnel_name_b: %s" % (tunnel_name_a, tunnel_name_b))
        expected_flow_details_without_compress = [
            # Configured Tx Actionto_autoib-ecvb_INET1-INET1
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Configured Tx Action', 'value': tunnel_name_a},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': tunnel_name_a},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': tunnel_name_a},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'udp'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Network Memory', 'value': "Disabled"},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': "No"},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Header Compression', 'value': "Yes"},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Payload Compression', 'value': "No"}
        ]

        expected_flow_details_with_compress = [
            # Configured Tx Actionto_autoib-ecvb_INET1-INET1
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Configured Tx Action', 'value': tunnel_name_a},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': tunnel_name_a},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': tunnel_name_a},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'udp'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Map Name', 'value': self.map_name},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Priority in Map', 'value': self.opt_priority},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Network Memory', 'value': "Balanced"},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': "Yes"},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Header Compression', 'value': "Yes"},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'Payload Compression', 'value': "Yes"}

        ]
        self.step.genStep("Verify flow is not optimized when boost is disabled or No opt policy configured.")
        if self.cur_deployment_data['sysConfig']['license']['ecBoost']:
            self.step.genStep("Boost license is Enabled on the appliance. disabling it")
            data = self.cur_deployment_data
            data['sysConfig']['license']['ecPlus'] = False
            data['sysConfig']['license']['ecBoost'] = False
            data['sysConfig']['license']['ecBoostBW'] = 0
            appliancePostBySp(RestURL.DEPLOYMENT, data, self.sp1)
            time.sleep(30)
        else:
            self.step.genInfo("Boost license is Already Disabled on the appliance.")

        self.step.genInfo("check status of link integrity test")
        self.wait_to_complete_test()
        self.run_link_integrity_test(bw="1000", duration="10", testprogram="iperf", path=self.tunnel_ids, dscp="any")
        self.get_result_iperf(self.app2)
        time.sleep(90)

        self.step.genStep("Verify Flow details")
        # self.appa_ip = '<redacted-ip>'
        # self.appb_ip = "<redacted-ip>"
        self.flow_count = 2
        assert_true(self.verifyFlowDetail(src_ip=self.appa_ip, dst_ip=self.appb_ip, sp=self.sp1, port=self.iperf_port,
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details_without_compress, ended_flow=True,
                                          end_time='5m'))

        self.wait_to_complete_test()
        time.sleep(60)
        self.step.genStep("Verify flow is optimized when boost is enabled and opt policy configured.")
        self.step.genStep("Enable Boost license in appliance A")
        data = self.cur_deployment_data
        data['sysConfig']['license']['ecPlus'] = True
        data['sysConfig']['license']['ecBoost'] = True
        data['sysConfig']['license']['ecBoostBW'] = 100000
        appliancePostBySp(RestURL.DEPLOYMENT, data, self.sp1)
        time.sleep(30)
        self.step.genInfo("add optimization policy rule in appliance A")
        self.addOPTRule(self.opt_rule, self.sp1)
        time.sleep(60)
        self.run_link_integrity_test(bw="1000", duration="10", testprogram="iperf", path=self.tunnel_ids, dscp="any")
        self.get_result_iperf(self.app2)
        time.sleep(90)
        self.step.genStep("Verify Flow details")
        self.flow_count = 2
        assert_true(self.verifyFlowDetail(src_ip=self.appa_ip, dst_ip=self.appb_ip, sp=self.sp1, port=self.iperf_port,
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details_with_compress, ended_flow=True,
                                          end_time='5m'))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.deleteOPTRule(self.map_name, self.opt_priority, self.sp1)
            appliancePostBySp(RestURL.DEPLOYMENT, self.cur_deployment_data, self.sp1)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)