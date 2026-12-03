import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.skip()
]
class Test013AddosVerifyCustomSrcLvlFpsFlowsOthersMinlBlMaxlCustomWithDiffActionsWithNonDefaultSegment(SystemVxoaAddos, TestCase):
    """
     VXOA-73791 Functional	Verify Custom threshold when Classification is set to "source level", Metric is set "fps flows", IP protocol is "Others", with the minimum label set as "Baseline" and maximum label set as "Custom," with the minimum action set as "Log" with all other max actions"
    author: gboga
    TC disable note: This test case is disabled because of resource constraints on the TG and appliances. sending 10k data in 1 sec is causing issues.
    Test steps:
            1. Create fpp profile and map profile to the non default segment and non default zone
            2. send traffic get the baseline values
            3. send traffic again
            4. verify Thresholds statistics for min_action=Log
            5. verify Thresholds statistics for max_action=Drop Excess
            6. verify Thresholds statistics for max_action=Log
            7. verify Thresholds statistics for max_action=Aggressive Ageing
            8. verify Thresholds statistics for max_action=blacklist-source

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
                            "classification": "source-ip",
                            "enable": True,
                            "is_custom_type": True,
                            "max_action": self.drive_data['max_actions'][0],
                            "max_label": "custom",
                            "max_value": 0,
                            "max_value_percent": 0.0004,
                            "metric": "new-flows",
                            "min_action": self.drive_data['min_actions'][0],
                            "min_label": "baseline",
                            "min_value": 0,
                            "min_value_percent": 0.0001,
                            "protocol": "ip"
                        }
                    }
        self.profiles = [
                {
                    "self": 0,
                    "aggr_age_time": 20,
                    "blacklist": "",
                    "blacklist_time": 60,
                    "comment": "",
                    "discard_non_syn_tcp": False,
                    "dpi_app_verify": False,
                    "embryonic_time": 30,
                    "enable": True,
                    "ftp_bounce_attack": True,
                    "ftp_fake_client_attack": True,
                    "icmp_verify": True,
                    "ip6_extension_deny": "",
                    "ip_option_deny": "",
                    "is_asymmetric": False,
                    "preset_threshold_type": "",
                    "profile_name": self.profile_name,
                    "rst_verify": True,
                    "share_committed_burst": True,
                    "spoof_check": False,
                    "strict_3way_tcp": False,
                    "tcp_oow_drop": False,
                    "tid": self.tid,
                    "udp_verify": True,
                    "whitelist": ""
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

        self.nepk_list = self.getAllApplianceID()
        self.proto = 'ip'
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.src_ip = self.testbed_params["tga2-eth1"]
        self.dst_ip = self.testbed_params["tgb2-eth1"]
        self.tga = createSpecificTgInfos(['tga2'], params_match_rule='full')
        self.tga_ses = self.tga[0]['tgsess']
        self.threshold = "0"
        self.stat = 'New Flows'

    def test_013_addos_verify_custom_src_lvl_fps_flows_others_minl_bl_maxl_custom_with_diff_actions_with_non_default_segment(self):

        self.init()
        self.step.genStep('Remove all existing firewall protection profiles')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('Add firewall protection profile with min action is log and max action is drop_excess')
        self.add_firewall_protection_profile(self.nepk_list[0], self.profiles, self.profile_maps)
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=100, count=4)
        self.step.genStep('verify Thresholds statistics actions')
        min_action = self.drive_data['min_actions_values'][0]
        self.step.genInfo('verify Thresholds statistics for min_action=%s' % min_action)
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.src_ip, th_action=min_action)
        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')

        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=100, count=20)
        self.step.genStep('verify Thresholds statistics actions')
        max_action = self.drive_data['max_actions_values'][0]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.src_ip, th_action=max_action)
        self.step.genStep('Verify %s stat count for %s protocol' % (self.stat, self.proto))
        self.verify_tcp_udp_icmp_ip_drop_counter(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.src_ip, stat=self.stat)
        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')

        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][1]
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(20)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.red_segment, self.red_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=100, count=20)
        max_action = self.drive_data['max_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.src_ip, th_action=max_action)
        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')

        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][2]
        self.proto = 'ip'
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(30)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.red_segment, self.red_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=100, count=20)
        time.sleep(10)
        max_action = self.drive_data['max_actions_values'][2]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.src_ip, th_action=max_action)
        self.step.genStep('Verify %s stat count for %s protocol' % (self.stat, self.proto))
        self.verify_tcp_udp_icmp_ip_drop_counter(self.allspsessions[0], self.default_segment, self.default_zone, src_ip=self.src_ip, stat=self.stat)
        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')

        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][3]
        self.proto = 'ip'
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(30)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.red_segment, self.red_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.step.genStep('clear denylist')
        self.allspsessions[0].execute('clear denylist all')
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=100, count=20)
        time.sleep(10)
        status = self.drive_data['blacklist_status'][0]
        self.step.genInfo('verify source ip=%s is in blocked state' % self.src_ip)
        self.verify_denylist(self.allspsessions[0], self.src_ip, status)
        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')
        time.sleep(40)
        self.step.genStep('wait for Block duration which is 60 seconds configured in profile to become src_ip to reachable')
        time.sleep(60)
        status = self.drive_data['blacklist_status'][1]
        self.step.genInfo('verify source ip=%s is in unblocked state' % self.src_ip)
        self.verify_denylist(self.allspsessions[0], self.src_ip, status)

    def tearDown(self):

        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')
        self.allspsessions[0].execute('clear denylist all')
        self.delete_protection_profile(self.nepk_list[0])
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




