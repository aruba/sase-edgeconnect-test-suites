import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_034_addos_verify_smart_burst_flows_details
]
class Test034AddosVerifySmartBurstFlowDetails(SystemVxoaAddos, TestCase):
    """
    VXOA-74055 Functional Verify Smart Burst flow details page for "Smart Burst Color Mark" field.
    author: gboga
    Test steps:
            1. update deployment page with all the interfaces with non default same zone and different non default segments
            2. Create fpp profiles and map profile to the different non default segments and same non default zone
            3. send traffic from tga1, tga2, tga3
            4. verify "Smart Burst Color Mark" field in flow details page for committed baseline, committed burst and excess burst.

    Feature Name: Adaptive DDOS (ADDOS)
    Support From: 9.5.0+
    """
    def init(self):

        self.all_segments = self.drive_data['all_segments']
        self.zones = self.drive_data["zones"]
        self.profile_name_blp = "baseline_plus"
        self.profile_name_cmb = "committed_burst"
        self.profile_name_ecb = "excess_burst"
        self.tid_blp = {
                    "0": {
                          "self": 0,
                          "classification": "aggregate",
                          "enable": True,
                          "is_custom_type": True,
                          "max_action": "drop-excess",
                          "max_label": "baseline-plus",
                          "max_value_percent": 50,
                          "metric": "concurrent-flows",
                          "min_action": "log",
                          "min_label": "baseline",
                          "min_value_percent": 25,
                          "protocol": "all"
                    }
                }
        self.tid_cmb = {
            "0": {
                "self": 0,
                "classification": "aggregate",
                "enable": True,
                "is_custom_type": True,
                "max_action": "drop-excess",
                "max_label": "committed-burst",
                "max_value_percent": 50,
                "metric": "concurrent-flows",
                "min_action": "log",
                "min_label": "baseline",
                "min_value_percent": 25,
                "protocol": "all"
            }
        }
        self.tid_ecb = {
            "0": {
                "self": 0,
                "classification": "aggregate",
                "enable": True,
                "is_custom_type": True,
                "max_action": "drop-excess",
                "max_label": "excess-burst",
                "max_value_percent": 50,
                "metric": "concurrent-flows",
                "min_action": "aggressive-ageing",
                "min_label": "baseline",
                "min_value_percent": 25,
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
                    "profile_name": self.profile_name_blp,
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
                    "preset_threshold_type": "autoRateLimit",
                    "tid": self.tid_blp,
                    "comment": "",
                    "share_committed_burst": True,
                    "apply_internal_ip_reputation": False,
                    "internal_ip_reputation_bad_action": "drop-excess",
                    "apply_external_ip_reputation": False,
                    "external_ip_reputation_bad_action": "drop-excess"
                },
                {
                    "self": 1,
                    "discard_non_syn_tcp": False,
                    "dpi_app_verify": False,
                    "enable": True,
                    "ftp_bounce_attack": True,
                    "ftp_fake_client_attack": True,
                    "icmp_verify": True,
                    "is_asymmetric": False,
                    "profile_name": self.profile_name_cmb,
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
                    "preset_threshold_type": "autoRateLimit",
                    "tid": self.tid_cmb,
                    "comment": "",
                    "share_committed_burst": True,
                    "apply_internal_ip_reputation": False,
                    "internal_ip_reputation_bad_action": "drop-excess",
                    "apply_external_ip_reputation": False,
                    "external_ip_reputation_bad_action": "drop-excess"
                },
                {
                    "self": 2,
                    "discard_non_syn_tcp": False,
                    "dpi_app_verify": False,
                    "enable": True,
                    "ftp_bounce_attack": True,
                    "ftp_fake_client_attack": True,
                    "icmp_verify": True,
                    "is_asymmetric": False,
                    "profile_name": self.profile_name_ecb,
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
                    "preset_threshold_type": "autoRateLimit",
                    "tid": self.tid_ecb,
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
        self.default_segment_id = 0
        self.red_segment_id = self.get_segment_id(self.red_segment)
        self.blue_segment_id = self.get_segment_id(self.blue_segment)
        self.default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.default_zone)
        self.red_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.red_zone)
        self.blue_zone_id = self.get_zone_id_vrf(segment_name=self.blue_segment, zone_name=self.blue_zone)

        self.profile_maps = [
                {
                    "zone_id": self.default_zone_id,
                    "profile_name": self.profile_name_blp,
                    "stats_export": True
                },
                {
                    "zone_id": self.red_zone_id,
                    "profile_name": self.profile_name_cmb,
                    "stats_export": True
                },
                {
                    "zone_id": self.blue_zone_id,
                    "profile_name": self.profile_name_ecb,
                    "stats_export": True
                }
            ]

        self.internal_ip_reputation = {
            "bad_session_count": 20,
            "enable": False,
            "good_session_count": 20
        }

        appa_json_data = applianceGet(RestURL.DEPLOYMENT)
        self.appa_orig_dp_data = copy.deepcopy(appa_json_data)
        appb_json_data = applianceGet(RestURL.DEPLOYMENT, other_app='yes')
        self.appb_orig_dp_data = copy.deepcopy(appb_json_data)

        self.nepk_list = self.getAllApplianceID()
        self.proto = 'icmp'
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
        self.threshold = 0
        self.zones_all = [self.default_zone] * 2 + [self.red_zone] * 3
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.ecva_labels = self.drive_data['ecva_labels']
        self.ecvb_labels = self.drive_data['ecvb_labels']
        self.ecva_vrfs = [self.default_segment] * 3 + [self.red_segment, self.blue_segment]
        self.ecvb_vrfs = [self.default_segment] * 3 + [self.red_segment, self.blue_segment]
        self.expected_bls_flow_details = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Firewall Protection', 'flow_field': 'Smart Burst Color Mark', 'value': "Green (Committed Baseline)"}]
        self.expected_cbs_flow_details = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Firewall Protection', 'flow_field': 'Smart Burst Color Mark', 'value': "Yellow (Committed Burst)"}]

        self.expected_cbs_flow_details1 = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Firewall Protection', 'flow_field': 'Smart Burst Color Mark',
             'value': "Green (Committed Baseline)"}]

        self.expected_ebs_flow_details = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.blue_segment + ' (%s)' % self.blue_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.blue_segment + ' (%s)' % self.blue_segment_id},
            {'section': 'General', 'sub_section': 'Firewall Protection', 'flow_field': 'Smart Burst Color Mark', 'value': "Orange (Excess Burst)"}]

    def test_034_addos_verify_smart_burst_flows_details(self):

        self.init()
        self.step.genStep('Remove all existing firewall protection profiles')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('Add firewall protection profile with auto_rate_limit preset')
        self.add_firewall_protection_profile(self.nepk_list[0], self.profiles, self.profile_maps, iir=self.internal_ip_reputation)
        time.sleep(65)  # this is to make auto rate limits to update
        self.step.genStep('Configure committed baseline capacity as 2 for default zone')
        self.allspsessions[0].execute("internal s m - /security/ddos/config/baseline_learning/src_zone/%s/zone/committed_baseline value uint32 2" % (self.default_zone_id))
        self.step.genStep('verify baseline plus flow')
        self.step.genStep('send traffic from tga1 to tgb1')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga1_src_ip, tg=self.tga1_ses, dst_ip=self.tgb1_dst_ip, t_type="single", proto=self.proto)
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.tga1_src_ip, dst_ip=self.tgb1_dst_ip, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=self.expected_bls_flow_details))
        self.step.genStep('stop traffic')
        self.tga1_ses.execute('pkill hping3')
        time.sleep(65)  # this is to make auto rate limits to update

        self.step.genStep('Configure committed baseline capacity as 0 for red zone')
        self.allspsessions[0].execute("internal s m - /security/ddos/config/baseline_learning/src_zone/%s/zone/committed_baseline value uint32 0" % (self.red_zone_id))
        self.step.genStep('verify committed burst flow')
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb2_dst_ip,
                                     t_type="single", proto=self.proto)
        time.sleep(50)
        assert_true(self.verifyFlowDetail(src_ip=self.tga2_src_ip, dst_ip=self.tgb2_dst_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=self.expected_cbs_flow_details1))
        self.tga2_ses.execute('pkill hping3')
        time.sleep(20)
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb2_dst_ip, t_type="single", proto=self.proto)
        time.sleep(30)
        assert_true(self.verifyFlowDetail(src_ip=self.tga2_src_ip, dst_ip=self.tgb2_dst_ip, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=self.expected_cbs_flow_details))
        self.step.genStep('stop traffic')
        self.tga2_ses.execute('pkill hping3')
        time.sleep(65)  # this is to make auto rate limits to update

        self.step.genStep('Configure committed baseline and committed burst capacities to 0 for blue zone')
        self.allspsessions[0].execute("internal s m - /security/ddos/config/baseline_learning/src_zone/%s/zone/committed_baseline value uint32 0" % (self.blue_zone_id))
        self.allspsessions[0].execute("internal s m - /security/ddos/config/baseline_learning/src_zone/%s/zone/committed_burst value uint32 0" % (self.blue_zone_id))
        self.step.genStep('verify committed burst flow')
        self.step.genStep('send traffic from tga3 to tgb3')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga3_src_ip, tg=self.tga3_ses, dst_ip=self.tgb3_dst_ip, t_type="single", proto=self.proto)
        assert_true(self.verifyFlowDetail(src_ip=self.tga3_src_ip, dst_ip=self.tgb3_dst_ip, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=self.expected_ebs_flow_details))

    def tearDown(self):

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




