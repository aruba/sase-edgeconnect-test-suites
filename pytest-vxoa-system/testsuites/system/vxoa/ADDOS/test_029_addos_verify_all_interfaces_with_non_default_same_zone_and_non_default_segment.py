import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_029_addos_verify_all_interfaces_with_non_default_same_zone_and_non_default_segment
]
class Test029AddosVerifyAllInterfacesWithNonDefaultSameZoneAndNonDefaultSegment(SystemVxoaAddos, TestCase):
    """
    VXOA-73807 Functional	Verify Behavior when All Interfaces are Part of Non Default Same Zone and Non Default Segment
    author: gboga
    Test steps:
            1. update deployment page with all the interfaces with non default same zone and non default segment
            2. Create auto_rate_limit existing fpp profile and map profile to the different non default segment and same non default zone
            3. send traffic from tga1, tga2, tga3
            4. verify Thresholds statistics max_action for all the threshold configurations.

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
                          "is_custom_type": False,
                          "max_action": "drop-excess",
                          "max_label": "custom",
                          "max_value": 0,
                          "max_value_percent": 4,
                          "metric": "concurrent-flows",
                          "min_action": "log",
                          "min_label": "baseline",
                          "min_value": 0,
                          "min_value_percent": 3,
                          "protocol": "all"
                    },
                    "1": {
                          "self": 1,
                          "classification": "source-ip",
                          "enable": True,
                          "is_custom_type": False,
                          "max_action": "aggressive-ageing",
                          "max_label": "custom",
                          "max_value": 0,
                          "max_value_percent": 0.8999999761581421,
                          "metric": "new-flows",
                          "min_action": "log",
                          "min_label": "baseline",
                          "min_value": 0,
                          "min_value_percent": 0.6000000238418579,
                          "protocol": "all"
                    },
                    "2": {
                          "self": 2,
                          "classification": "source-ip",
                          "enable": True,
                          "is_custom_type": False,
                          "max_action": "aggressive-ageing",
                          "max_label": "custom",
                          "max_value": 0,
                          "max_value_percent": 1.399999976158142,
                          "metric": "embryonic-flows",
                          "min_action": "log",
                          "min_label": "baseline",
                          "min_value": 0,
                          "min_value_percent": 0.8999999761581421,
                          "protocol": "all"
                    },
                    "3": {
                          "self": 3,
                          "classification": "aggregate",
                          "enable": True,
                          "is_custom_type": False,
                          "max_action": "drop-excess",
                          "max_label": "custom",
                          "max_value": 0,
                          "max_value_percent": 50,
                          "metric": "concurrent-flows",
                          "min_action": "aggressive-ageing",
                          "min_label": "baseline",
                          "min_value": 0,
                          "min_value_percent": 5,
                          "protocol": "all"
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
                    "preset_threshold_type": "autoRateLimit",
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

        self.default_zone = self.zones[0]
        self.red_zone = self.zones[1]
        default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.red_zone)
        red_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.red_zone)
        blue_zone_id = self.get_zone_id_vrf(segment_name=self.blue_segment, zone_name=self.red_zone)

        self.profile_maps = [
                {
                    "zone_id": default_zone_id,
                    "profile_name": self.profile_name,
                    "stats_export": True
                },
                {
                    "zone_id": red_zone_id,
                    "profile_name": self.profile_name,
                    "stats_export": True
                },
                {
                    "zone_id": blue_zone_id,
                    "profile_name": self.profile_name,
                    "stats_export": True
                }
            ]

        appa_json_data = applianceGet(RestURL.DEPLOYMENT)
        self.appa_orig_dp_data = copy.deepcopy(appa_json_data)
        appb_json_data = applianceGet(RestURL.DEPLOYMENT, other_app='yes')
        self.appb_orig_dp_data = copy.deepcopy(appb_json_data)

        self.nepk_list = self.getAllApplianceID()
        self.proto = 'tcp'
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tga1_src_ip = self.testbed_params["tga1-eth1"]
        self.tgb1_dst_ip = self.testbed_params["tgb1-eth1"]
        self.tga1 = createSpecificTgInfos(['tga1'], params_match_rule='full')
        self.tga1_ses = self.tga1[0]['tgsess']
        self.tga2_src_ip = self.testbed_params["tga2-eth1"]
        self.tgb2_dst_ip = self.testbed_params["tgb2-eth1"]
        self.tga2 = createSpecificTgInfos(['tga2'], params_match_rule='full')
        self.tga2_ses = self.tga2[0]['tgsess']
        self.tga3_src_ip = self.testbed_params["tga3-eth1"]
        self.tgb3_dst_ip = self.testbed_params["tgb3-eth1"]
        self.tga3 = createSpecificTgInfos(['tga3'], params_match_rule='full')
        self.tga3_ses = self.tga3[0]['tgsess']
        self.threshold_0 = 0
        self.threshold_1 = 1
        self.threshold_2 = 2
        self.threshold_3 = 3
        self.zones_all = [self.default_zone] * 2 + [self.red_zone] * 3
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.ecva_labels = self.drive_data['ecva_labels']
        self.ecvb_labels = self.drive_data['ecvb_labels']
        self.ecva_vrfs = [self.default_segment] * 3 + [self.red_segment, self.blue_segment]
        self.ecvb_vrfs = [self.default_segment] * 3 + [self.red_segment, self.blue_segment]

    def test_029_addos_verify_all_interfaces_with_non_default_same_zone_and_non_default_segment(self):

        self.init()
        self.step.genStep('Remove all existing firewall protection profiles')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('update deployment page with red zone and red segment')
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.ecva_intfs, labels=self.ecva_labels, vrfs=self.ecva_vrfs, zones=self.zones_all)
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.ecvb_intfs, labels=self.ecvb_labels, vrfs=self.ecvb_vrfs, zones=self.zones_all)

        self.step.genStep('Add firewall protection profile with auto_rate_limit preset')
        self.add_firewall_protection_profile(self.nepk_list[0], self.profiles, self.profile_maps)
        time.sleep(200)     # sleep for 200 sec to reset the Thresholds Stats min value to 300
        self.step.genStep('send traffic from tga1 to tgb1')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga1_src_ip, tg=self.tga1_ses, dst_ip=self.tgb1_dst_ip, t_type="flood", proto=self.proto, usec=10)
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb2_dst_ip, t_type="flood", proto=self.proto, usec=10)
        self.step.genStep('send traffic from tga3 to tgb3')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga3_src_ip, tg=self.tga3_ses, dst_ip=self.tgb3_dst_ip, t_type="flood", proto=self.proto, usec=10)
        time.sleep(8)
        self.step.genStep('verify Thresholds statistics actions')

        min_action = self.drive_data['min_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (min_action, self.threshold_3))
        self.verify_threshold_stats_zone_action(self.allspsessions[0], self.default_segment, self.red_zone, th_action=min_action, tid=self.threshold_3)
        max_action = self.drive_data['max_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_2))
        self.verify_threshold_stats_action(self.allspsessions[0], self.default_segment, self.red_zone, src_ip=self.tga1_src_ip, th_action=max_action, tid=self.threshold_2)
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_1))
        self.verify_threshold_stats_action(self.allspsessions[0], self.default_segment, self.red_zone, src_ip=self.tga1_src_ip, th_action=max_action, tid=self.threshold_1)
        max_action = self.drive_data['max_actions_values'][2]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_0))
        self.verify_threshold_stats_action(self.allspsessions[0], self.default_segment, self.red_zone, src_ip=self.tga1_src_ip, th_action=max_action, tid=self.threshold_0)

        min_action = self.drive_data['min_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (min_action, self.threshold_3))
        self.verify_threshold_stats_zone_action(self.allspsessions[0], self.red_segment, self.red_zone, th_action=min_action, tid=self.threshold_3)
        max_action = self.drive_data['max_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_2))
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.tga2_src_ip, th_action=max_action, tid=self.threshold_2)
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_1))
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.tga2_src_ip, th_action=max_action, tid=self.threshold_1)
        max_action = self.drive_data['max_actions_values'][2]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_0))
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.tga2_src_ip, th_action=max_action, tid=self.threshold_0)

        min_action = self.drive_data['min_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (min_action, self.threshold_3))
        self.verify_threshold_stats_zone_action(self.allspsessions[0], self.blue_segment, self.red_zone, th_action=min_action, tid=self.threshold_3)
        max_action = self.drive_data['max_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_2))
        self.verify_threshold_stats_action(self.allspsessions[0], self.blue_segment, self.red_zone, src_ip=self.tga3_src_ip, th_action=max_action, tid=self.threshold_2)
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_1))
        self.verify_threshold_stats_action(self.allspsessions[0], self.blue_segment, self.red_zone, src_ip=self.tga3_src_ip, th_action=max_action, tid=self.threshold_1)
        max_action = self.drive_data['max_actions_values'][2]
        self.step.genInfo('verify Thresholds statistics for max_action=%s and tid=%s' % (max_action, self.threshold_0))
        self.verify_threshold_stats_action(self.allspsessions[0], self.blue_segment, self.red_zone, src_ip=self.tga3_src_ip, th_action=max_action, tid=self.threshold_0)

    def tearDown(self):

        self.step.genInfo("Restore deployment for appliance.")
        appliancePost(RestURL.DEPLOYMENT, self.appa_orig_dp_data)
        appliancePost(RestURL.DEPLOYMENT, self.appb_orig_dp_data, other_app='yes')
        self.step.genStep('stop traffic')
        self.tga1_ses.execute('pkill hping3')
        self.tga2_ses.execute('pkill hping3')
        self.tga3_ses.execute('pkill hping3')
        self.delete_protection_profile(self.nepk_list[0])
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



