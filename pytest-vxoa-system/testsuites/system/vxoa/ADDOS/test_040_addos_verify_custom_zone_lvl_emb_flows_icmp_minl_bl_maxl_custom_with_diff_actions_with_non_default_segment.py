import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_040_addos_verify_custom_zone_lvl_emb_flows_icmp_minl_bl_maxl_custom_with_diff_actions_with_non_default_segment
]
class Test040AddosVerifyCustomZoneLvlEmbFlowsIcmpMinlBlMaxlCustomWithDiffActions(SystemVxoaAddos, TestCase):
    """
    VXOA-75803: Functional	Verify Custom threshold when Classification is set to "zone level", Metric is set "Embryonic flows", IP protocol is "ICMP", with the minimum label set as "Baseline" and maximum label set as "Custom," with the minimum action set as "Log" with all other max actions"
    author: gboga
    Test steps:
            1. Create fpp profile and map profile to the non default segment and non default zone
            2. send traffic again
            3. verify Thresholds statistics for min_action=Log
            4. verify Thresholds statistics for max_action=Drop Excess
            5. verify Thresholds statistics for max_action=Log
            6. verify Thresholds statistics for max_action=Aggressive Ageing

    Feature Name: Adaptive DDOS (ADDOS)
    Support From: 9.5.0+
    """
    def init(self):

        self.all_segments = self.drive_data['all_segments']
        self.zones = self.drive_data["zones"]
        self.profile_name = "Auto_Rate_Limit"
        self.tid = {
                        "0": {
                            "self": 0,
                            "classification": "aggregate",
                            "enable": True,
                            "is_custom_type": True,
                            "max_action": self.drive_data['max_actions'][0],
                            "max_label": "custom",
                            "max_value_percent": 3.2,
                            "metric": "embryonic-flows",
                            "min_action": self.drive_data['min_actions'][0],
                            "min_label": "baseline",
                            "min_value_percent": 3.1,
                            "protocol": "icmp"
                        }
                    }
        self.profiles = [
                {
                    "self": 0,
                    "discard_non_syn_tcp": False,
                    "dpi_app_verify": False,
                    "enable": True,
                    "ftp_bounce_attack": True,
                    "ftp_fake_client_attack": True,
                    "icmp_verify": True,
                    "is_asymmetric": False,
                    "profile_name": self.profile_name,
                    "rst_verify": True,
                    "spoof_check": False,
                    "strict_3way_tcp": False,
                    "udp_verify": True,
                    "whitelist": "",
                    "blacklist": "",
                    "aggr_age_time": 20,
                    "ip_option_deny": "",
                    "ip6_extension_deny": "",
                    "blacklist_time": 60,  # default is 900, for this test case we are setting it to 60 seconds
                    "embryonic_time": 30,
                    "embryonic_non_tcp_time": 60,
                    "preset_threshold_type": "",
                    "tid": self.tid,
                    "comment": "",
                    "share_committed_burst": True,
                    "apply_internal_ip_reputation": False,
                    "internal_ip_reputation_bad_action": "drop-excess",
                    "apply_external_ip_reputation": False,
                    "external_ip_reputation_bad_action": "drop-excess"
                }
            ]

        self.red_zone = self.zones[1]
        red_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.red_zone)
        self.profile_maps = [
            {
                "zone_id": red_zone_id,
                "profile_name": self.profile_name,
                "stats_export": True
            }
        ]

        self.internal_ip_reputation = {
            "bad_session_count": 20,
            "enable": False,
            "good_session_count": 20
        }

        self.nepk_list = self.getAllApplianceID()
        self.proto = 'icmp'
        self.proto_icmp = 'icmp_scapy'
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.src_ip = self.testbed_params["tga2-eth1"]
        self.dst_ip = self.testbed_params["tgb2-eth1"]
        self.tga = createSpecificTgInfos(['tga2'], params_match_rule='full')
        self.tga_ses = self.tga[0]['tgsess']
        self.threshold = "0"

    def test_040_addos_verify_custom_zone_lvl_emb_flows_icmp_minl_bl_maxl_custom_with_diff_actions_with_non_default_segment(self):

        self.init()
        self.step.genStep('Remove all existing firewall protection profiles')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('Add firewall protection profile with min action is log and max action is drop_excess')
        self.add_firewall_protection_profile(self.nepk_list[0], self.profiles, self.profile_maps, iir=self.internal_ip_reputation)
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto_icmp, usec=100, count=310)
        time.sleep(10)
        self.step.genStep('verify Thresholds statistics actions')
        min_action = self.drive_data['min_actions_values'][0]
        self.step.genInfo('verify Thresholds statistics for min_action=%s' % min_action)
        self.verify_threshold_stats_zone_action(self.allspsessions[0], self.red_segment, self.red_zone, th_action=min_action)
        self.stophpingtraffic(self.tga_ses)
        time.sleep(40)

        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto_icmp, usec=10, count=345)
        time.sleep(10)
        self.step.genStep('verify Thresholds statistics actions')
        max_action = self.drive_data['max_actions_values'][0]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_zone_action(self.allspsessions[0], self.red_segment, self.red_zone, th_action=max_action)
        self.stophpingtraffic(self.tga_ses)
        time.sleep(30)

        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][1]
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(30)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.red_segment, self.red_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto_icmp, usec=100, count=350)
        time.sleep(10)
        max_action = self.drive_data['max_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_zone_action(self.allspsessions[0], self.red_segment, self.red_zone, th_action=max_action)
        self.stophpingtraffic(self.tga_ses)

        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][2]
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(30)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.red_segment, self.red_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genStep('send traffic from tga1 to tgb1')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto_icmp, usec=100, count=350)
        time.sleep(10)
        max_action = self.drive_data['max_actions_values'][2]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_zone_action(self.allspsessions[0], self.red_segment, self.red_zone, th_action=max_action)

    def tearDown(self):

        self.stophpingtraffic(self.tga_ses)
        self.allspsessions[0].execute('clear denylist all')
        self.delete_protection_profile(self.nepk_list[0])
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




