import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_036_addos_verify_minvalue_less_than_maxvalue
]
class Test036AddosVerifyMinvalueLessthanMaxvalue(SystemVxoaAddos, TestCase):
    """
    VXOA-75532 Functional Verify minvalue is less than the maxvalue
    author: gboga
    Test steps:
            1. Create fpp profile and map profile to the default segment and default zone
            2. send traffic get the baseline values
            3. verify the min value is less than max value
            4. change the max_action to Aggressive Ageing
            5. send traffic get the baseline values
            6. verify the min value is less than max value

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
                            "max_value_percent": 4,
                            "metric": "concurrent-flows",
                            "min_action": self.drive_data['min_actions'][0],
                            "min_label": "baseline",
                            "min_value": 0,
                            "min_value_percent": 1,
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
        self.stat = 'Concurrent Flows'

    def test_036_addos_verify_minvalue_less_than_maxvalue(self):

        self.init()
        self.step.genStep('Remove all existing firewall protection profiles')
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genStep('Add firewall protection profile with min action is log and max action is drop_excess')
        self.add_firewall_protection_profile(self.nepk_list[0], self.profiles, self.profile_maps)
        self.step.genStep('send traffic from tga1 to tgb1')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=1000)
        time.sleep(10)
        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')
        time.sleep(60)
        min_max_result = self.get_min_max_limits(self.allspsessions[0], self.default_segment, self.default_zone, self.threshold)
        self.step.genInfo('min value = %s and max_value = %s' % (min_max_result[0], min_max_result[1]))
        self.step.genInfo("Verify min value is less than max value")
        assert_true(min_max_result[0] <= min_max_result[1])
        min_action = self.drive_data['min_actions'][0]
        max_action = self.drive_data['max_actions'][1]
        self.step.genInfo('Change the threshold min and max actions to min=%s and max=%s' % (min_action, max_action))
        self.change_threshold_profile(self.nepk_list[0], min_action=min_action, max_action=max_action)
        time.sleep(30)
        min_max_actions = self.get_min_max_actions(self.allspsessions[0], self.default_segment, self.default_zone, self.threshold)
        assert_true(min_action.lower() == min_max_actions[0].lower())
        assert_true(max_action.lower() == min_max_actions[1].lower())
        self.step.genStep('send traffic from tga1 to tgb1')
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tga_ses, dst_ip=self.dst_ip, t_type="flood", proto=self.proto, usec=100)
        time.sleep(60)
        min_max_result = self.get_min_max_limits(self.allspsessions[0], self.default_segment, self.default_zone, self.threshold)
        self.step.genInfo('min value = %s and max_value = %s' % (min_max_result[0], min_max_result[1]))
        self.step.genInfo("Verify min value is less than max value")
        assert_true(min_max_result[0] <= min_max_result[1])

    def tearDown(self):

        self.step.genStep('stop traffic')
        self.tga_ses.execute('pkill hping3')
        self.delete_protection_profile(self.nepk_list[0])
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




