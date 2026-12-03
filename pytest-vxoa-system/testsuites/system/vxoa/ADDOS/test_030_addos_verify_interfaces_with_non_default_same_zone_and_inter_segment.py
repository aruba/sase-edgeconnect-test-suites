import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_030_addos_verify_interfaces_with_non_default_same_zone_and_inter_segment
]
class Test030AddosVerifyInterfacesWithNonDefaultSameZoneAndInterSegment(SystemVxoaAddos, TestCase):
    """
    VXOA-74051 Functional Verify Behavior when Interfaces are Part of Non Default Same Zone and non default inter Segment
    author: gboga
    Test steps:
            1. update deployment page with lan1 interface with non default same zone and non default inter segment
            2. Create fpp profile and map profile to the red segment and red zone
            3. send traffic from tga2 to tgb3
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
                "is_custom_type": True,
                "max_action": self.drive_data['max_actions'][0],
                "max_label": "custom",
                "max_value_percent": 3.2,
                "metric": "concurrent-flows",
                "min_action": self.drive_data['min_actions'][0],
                "min_label": "baseline",
                "min_value_percent": 3.1,
                "protocol": "all"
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
        self.default_zone = self.zones[0]
        self.red_zone = self.zones[1]
        self.blue_zone = self.zones[2]
        # default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.red_zone)
        red_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.red_zone)
        # blue_zone_id = self.get_zone_id_vrf(segment_name=self.blue_segment, zone_name=self.red_zone)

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
        self.proto = 'tcp'
        self.proto_gre = 'gre'
        self.proto_icmp = 'icmp_scapy'
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tga2_src_ip = self.testbed_params["tga2-eth1"]
        self.tgb3_dst_ip = self.testbed_params["tgb3-eth1"]
        self.dnat_dest_ip = '.'.join(self.tgb3_dst_ip.split(".")[:3]) + ".0/24"
        self.tga2 = createSpecificTgInfos(['tga2'], params_match_rule='full')
        self.tga2_ses = self.tga2[0]['tgsess']
        self.threshold = 0

    def test_030_addos_verify_interfaces_with_non_default_same_zone_and_inter_segment(self):

        self.init()
        self.step.genStep('Remove all existing firewall protection profiles')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('Add firewall protection profile with auto_rate_limit preset')
        self.add_firewall_protection_profile(self.nepk_list[0], self.profiles, self.profile_maps, iir=self.internal_ip_reputation)
        time.sleep(30)
        self.addIntersegment_DNAT(src_segment=self.red_segment, dst_segment=self.blue_segment, dst_ip=self.dnat_dest_ip)
        self.addSecurityPolicy_vrf(src_zone=self.red_zone, dst_zone=self.blue_zone, src_segment=self.red_segment, dst_segment=self.blue_segment, action="allow")
        self.step.genStep('send traffic from tga2 to tgb3')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb3_dst_ip, t_type="flood", proto=self.proto, usec=100)
        time.sleep(8)
        self.step.genStep('verify Thresholds statistics actions')

        min_action = self.drive_data['min_actions_values'][0]
        self.step.genInfo('verify Thresholds statistics for min_action=%s' % min_action)
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.tga2_src_ip, th_action=min_action)
        self.step.genStep('stop traffic')
        self.tga2_ses.execute('pkill hping3')

        self.step.genStep('send traffic from tga2 to tgb3')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb3_dst_ip, t_type="flood", proto=self.proto, usec=100)
        self.step.genStep('verify Thresholds statistics actions')
        max_action = self.drive_data['max_actions_values'][0]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.tga2_src_ip, th_action=max_action)
        self.step.genStep('stop traffic')
        self.tga2_ses.execute('pkill hping3')

        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][1]
        self.proto = 'udp'
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(50)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.red_segment, self.red_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genStep('send traffic from tga2 to tgb3')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb3_dst_ip, t_type="flood", proto=self.proto, usec=100)
        time.sleep(10)
        max_action = self.drive_data['max_actions_values'][1]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.tga2_src_ip, th_action=max_action)
        self.step.genStep('stop traffic')
        self.tga2_ses.execute('pkill hping3')

        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][2]
        self.proto = 'icmp'
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(50)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.red_segment, self.red_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genStep('send traffic from tga2 to tgb3')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb3_dst_ip, t_type="flood", proto=self.proto_icmp, usec=100, count=30)
        time.sleep(10)
        max_action = self.drive_data['max_actions_values'][2]
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.verify_threshold_stats_action(self.allspsessions[0], self.red_segment, self.red_zone, src_ip=self.tga2_src_ip, th_action=max_action)
        self.step.genStep('stop traffic')
        self.tga2_ses.execute('pkill hping3')

        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][3]
        self.proto = 'ip'
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(50)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.red_segment, self.red_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genInfo('verify Thresholds statistics for max_action=%s' % max_action)
        self.step.genStep('clear denylist')
        self.allspsessions[0].execute('clear denylist all')
        self.step.genStep('send traffic from tga2 to tgb3')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb3_dst_ip, t_type="flood", proto=self.proto_gre, usec=100, count=30)
        time.sleep(10)
        status = self.drive_data['blacklist_status'][0]
        self.step.genInfo('verify source ip=%s is in blocked state' % self.tga2_src_ip)
        self.verify_denylist(self.allspsessions[0], self.tga2_src_ip, status)
        self.step.genStep('stop traffic')
        self.tga2_ses.execute('pkill hping3')
        time.sleep(40)
        self.step.genStep('wait for Block duration which is 60 seconds configured in profile to become src_ip to reachable')
        time.sleep(60)
        status = self.drive_data['blacklist_status'][1]
        self.step.genInfo('verify source ip=%s is in unblocked state' % self.tga2_src_ip)
        self.verify_denylist(self.allspsessions[0], self.tga2_src_ip, status)


    def tearDown(self):

        self.step.genStep('stop traffic')
        self.tga2_ses.execute('pkill hping3')
        self.delete_protection_profile(self.nepk_list[0])
        self.deleteIntersegment_DNAT(segment=self.red_segment)
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

