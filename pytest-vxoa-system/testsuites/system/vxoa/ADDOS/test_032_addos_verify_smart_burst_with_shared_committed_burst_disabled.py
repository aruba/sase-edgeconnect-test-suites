import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_032_addos_verify_smart_burst_with_shared_committed_burst_disabled
]
class Test032AddosVerifySmartBurstWithSharedCommittedBurstDisabled(SystemVxoaAddos, TestCase):
    """
    VXOA-74053 Functional Verify Smart Burst Behavior when shared committed burst disabled
    author: gboga
    Test steps:
            1. update deployment page with all the interfaces with non default same zone and different non default segments
            2. Create fpp profiles and map profile to the different non default segments and same non default zone
            3. send traffic from tga1, tga2, tga3
            4. verify committed burst should not get shared.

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
                          "max_value": 0,
                          "max_value_percent": 50,
                          "metric": "concurrent-flows",
                          "min_action": "log",
                          "min_label": "baseline",
                          "min_value": 0,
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
                "max_value": 0,
                "max_value_percent": 50,
                "metric": "concurrent-flows",
                "min_action": "log",
                "min_label": "baseline",
                "min_value": 0,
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
                "max_value": 0,
                "max_value_percent": 50,
                "metric": "concurrent-flows",
                "min_action": "log",
                "min_label": "baseline",
                "min_value": 0,
                "min_value_percent": 25,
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
                    "profile_name": self.profile_name_blp,
                    "rst_verify": True,
                    "share_committed_burst": False,
                    "spoof_check": False,
                    "strict_3way_tcp": False,
                    "tcp_oow_drop": False,
                    "tid": self.tid_blp,
                    "udp_verify": True,
                    "whitelist": ""
                },
                {
                    "self": 1,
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
                    "profile_name": self.profile_name_cmb,
                    "rst_verify": True,
                    "share_committed_burst": False,
                    "spoof_check": False,
                    "strict_3way_tcp": False,
                    "tcp_oow_drop": False,
                    "tid": self.tid_cmb,
                    "udp_verify": True,
                    "whitelist": ""
                },
                {
                    "self": 2,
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
                    "profile_name": self.profile_name_ecb,
                    "rst_verify": True,
                    "share_committed_burst": False,
                    "spoof_check": False,
                    "strict_3way_tcp": False,
                    "tcp_oow_drop": False,
                    "tid": self.tid_ecb,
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
                    "profile_name": self.profile_name_blp,
                    "stats_export": True
                },
                {
                    "zone_id": red_zone_id,
                    "profile_name": self.profile_name_cmb,
                    "stats_export": True
                },
                {
                    "zone_id": blue_zone_id,
                    "profile_name": self.profile_name_ecb,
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
        self.threshold = 0
        self.zones_all = [self.default_zone] * 2 + [self.red_zone] * 3
        self.ecva_intfs = self.drive_data['ecva_interfaces']
        self.ecvb_intfs = self.drive_data['ecvb_interfaces']
        self.ecva_labels = self.drive_data['ecva_labels']
        self.ecvb_labels = self.drive_data['ecvb_labels']
        self.ecva_vrfs = [self.default_segment] * 3 + [self.red_segment, self.blue_segment]
        self.ecvb_vrfs = [self.default_segment] * 3 + [self.red_segment, self.blue_segment]

    def test_032_addos_verify_smart_burst_with_shared_committed_burst_disabled(self):

        self.init()
        self.step.genStep('Remove all existing firewall protection profiles')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('update deployment page with red zone and red segment')
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.ecva_intfs, labels=self.ecva_labels, vrfs=self.ecva_vrfs, zones=self.zones_all)
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.ecvb_intfs, labels=self.ecvb_labels, vrfs=self.ecvb_vrfs, zones=self.zones_all)

        self.step.genStep('Add firewall protection profile with auto_rate_limit preset')
        self.add_firewall_protection_profile(self.nepk_list[0], self.profiles, self.profile_maps)
        time.sleep(220)  # this is to make min value to 0

        self.step.genStep('Verify committed burst is not shared')
        self.step.genStep('send traffic from tga1 to tgb1')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga1_src_ip, tg=self.tga1_ses, dst_ip=self.tgb1_dst_ip, t_type="flood", proto=self.proto, usec=10)
        self.step.genStep('send traffic from tga2 to tgb2')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga2_src_ip, tg=self.tga2_ses, dst_ip=self.tgb2_dst_ip, t_type="flood", proto=self.proto, usec=10)
        self.step.genStep('send traffic from tga3 to tgb3')
        self.send_ping_or_tcp_or_udp(src_ip=self.tga3_src_ip, tg=self.tga3_ses, dst_ip=self.tgb3_dst_ip, t_type="flood", proto=self.proto, usec=10)
        self.verify_smart_burst_stats(self.allspsessions[0], self.default_segment, self.red_zone, label=self.profile_name_blp, sh_cb_enabled=False)
        self.verify_smart_burst_stats(self.allspsessions[0], self.red_segment, self.red_zone, label=self.profile_name_cmb, sh_cb_enabled=False)
        self.verify_smart_burst_stats(self.allspsessions[0], self.blue_segment, self.red_zone, label=self.profile_name_ecb, sh_cb_enabled=False)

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




