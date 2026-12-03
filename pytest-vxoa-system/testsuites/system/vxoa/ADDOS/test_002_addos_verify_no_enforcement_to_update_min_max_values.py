import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_002_addos_verify_no_enforcement_to_update_min_max_values
]
class Test002AddosVerifyNoEnforcementToUpdateMInMaxValues(SystemVxoaAddos, TestCase):
    """
     VXOA-73780 Verify Baselines calculated but not Enforce to update min and max values
     author: gboga
    Test steps:
            1. Create fpp profile and map profile to the default segment and default zone
            2. send traffic get the baseline values
            3. send traffic again
            4. verify alarm is generated (One or more DoS thresholds exceeded limit)
            5. verify min and max threshold status
            6. verify new baseline values should not get updated. old and new baseline values should be equal.
            7. Below example logs should present in  /var/log/addos_log
               (ex: baseline:21582 > baseline_min_max_delta:9216 Baselines will be calculated, But do not Enforce to update min and max values)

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
                        }
                    }
        self.profiles = [
                {
                    "self": 0,
                    "aggr_age_time": 20,
                    "blacklist": "",
                    "blacklist_time": 900,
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

        self.default_zone = self.zones[0]
        default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.default_zone)
        self.profile_maps = [
                {
                    "zone_id": default_zone_id,
                    "profile_name": self.profile_name,
                    "stats_export": True
                }
            ]

        self.nepk_list = self.getAllApplianceID()
        self.proto = 'tcp'
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.src_ip = self.testbed_params["tga1-eth1"]
        self.dst_ip = self.testbed_params["tgb1-eth1"]
        self.tga = createSpecificTgInfos(['tga1'], params_match_rule='full')
        self.tga_ses = self.tga[0]['tgsess']
        self.threshold = "0"
        self.alarm_source_1 = "FPP_MONITOR"
        self.alarm_description_1 = "One or more DoS thresholds exceeded limit"
        self.alarm_source_2 = "firewall protection profile / Auto rate limiting (segment:Default; zone:Default; classification:source-ip; metric:concurrent-flows; protocol:all)"
        self.alarm_description_2 = 'Auto-update of baseline for threshold is skipped since new baseline value is greater than "Baseline Freeze %" of configured Max Threshold'

    def test_002_addos_verify_no_enforcement_to_update_min_max_values(self):

        self.init()
        self.step.genStep('Remove all existing firewall protection profiles')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('Disable smart burst')
        self.allspsessions[0].execute("no ddos smart-burst enable")
        self.step.genStep('Add firewall protection profile')
        self.add_firewall_protection_profile(self.nepk_list[0], self.profiles, self.profile_maps)
        self.step.genStep('send traffic from tga1 to tgb1')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=100)
        time.sleep(15)
        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')
        self.step.genStep('waiting for 60 seconds to update the min max base line values')
        time.sleep(60)
        min_max_result = self.get_min_max_limits(self.allspsessions[0], self.default_segment, self.default_zone, self.threshold)
        self.step.genInfo('min value = %s and max_value = %s' % (min_max_result[0], min_max_result[1]))
        self.step.genInfo("Clear the /var/log/addos_log file")
        applianceCliToShell(self.allspsessions[0])
        self.allspsessions[0].execute(">/var/log/addos_log")
        applianceShellToCli(self.allspsessions[0])
        self.step.genStep('send traffic from tga1 to tgb1')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=10)
        self.step.genStep('waiting for 60 seconds to update the min max base line values')
        time.sleep(65)
        self.step.genStep('verify alarm')
        self.verify_alarm(self.sps[0], self.alarm_source_1, self.alarm_description_1, is_present=True) #VXOA-74010
        self.verify_alarm(self.sps[0], self.alarm_source_2, self.alarm_description_2, is_present=True) #VXOA-74010
        new_min_max_result = self.get_min_max_limits(self.allspsessions[0], self.default_segment, self.default_zone, self.threshold)
        self.step.genInfo('New min value = %s and New max_value = %s' % (new_min_max_result[0], new_min_max_result[1]))
        assert_true(new_min_max_result[0] == min_max_result[0])
        assert_true(new_min_max_result[1] == min_max_result[1])
        self.step.genStep("verify Baselines will be calculated, But do not Enforce to update min and max values message in /var/log/addos_log")
        applianceCliToShell(self.allspsessions[0])
        res = self.allspsessions[0].execute("cat /var/log/addos_log | grep -i 'Baselines will be calculated, But do not Enforce to update min and max values'")
        self.step.genInfo('res = %s' % res)
        assert_true(res)
        applianceShellToCli(self.allspsessions[0])
        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')
        # self.step.genStep('wait for 300 seconds to clear the alarm')
        # time.sleep(300)
        self.step.genStep('verify alarm cleared')
        self.verify_alarm(self.sps[0], self.alarm_source_1, self.alarm_description_1, is_present=False) #VXOA-74010
        self.verify_alarm(self.sps[0], self.alarm_source_2, self.alarm_description_2, is_present=False) #VXOA-74010

    def tearDown(self):

        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('Enable smart burst')
        self.allspsessions[0].execute("ddos smart-burst enable")
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




