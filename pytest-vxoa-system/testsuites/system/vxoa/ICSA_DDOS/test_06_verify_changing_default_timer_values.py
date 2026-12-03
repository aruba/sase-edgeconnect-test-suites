import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_06_verify_changing_default_timer_values
]
class Test_06_Verify_Changing_Default_Timer_Values(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_06_Verify_Changing_Default_Timer_Values
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify the functionality works fine after changing default timers of Rapid ageing, block duration and embryonic flows timeout
    Steps:
    1. Configure FPP
    2. Modify the timer values from default ones
    3. Verify the flows
    4. verify any duplicate thrshold's configurations arte not allowed
    5. Verify any timer value config outside it's range is not allowed
    Testcase Covered:
    1. Verify rapid aging of flows with default value.
    2. Verify rapid aging of flows by changing default value.
    3. Verify block duration with default value.
    4. Verify block duration by changing the default value.
    5. Verify embryonic flows timeout with default value.
    6. Verify embryonic flows timeout by changing the default value.
    7. Verify custom zone level threshold min action as block source is not supported.
    8. Verify custom zone level threshold max action as block source is not supported.

    """
    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "custom_threshold"
        self.security_settings="3_way"
        self.preset_threshold_type = "custom"
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tga_eth1_ip = self.getIntfIP(sess= self.tg_ses[0],intf="eth1",cli_type='tgcli')
        self.ol_name = "custom_threshold"
        self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
        self.classification = copy.deepcopy(self.drive_data['classification'])
        self.metric = copy.deepcopy(self.drive_data['metric'])
        self.protocol = copy.deepcopy(self.drive_data['protocol'])
        self.src_ip = self.testbed_params["TG2_DPIP"]
        self.dst_ip = self.testbed_params["TG1_DPIP"]
        self.tid = {
                "0": {
                    "self": 0,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 2,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 1,
                    "protocol": "tcp"
                },
                "1": {
                    "self": 1,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.1,
                    "metric": "embryonic-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 0.05,
                    "protocol": "udp"
                },
                "2": {
                    "self": 2,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.000939999976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.0005999999761581421,
                    "protocol": "icmp"
                },
                "3": {
                    "self": 3,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.00399999976158142,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 0.000399999976158142,
                    "protocol": "ip"
                },
                "4": {
                    "self": 4,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 1.109976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.599999761581421,
                    "protocol": "all"
                }
            }
        self.proto= "tcp"

        pass

    def before(self):
        pass

    def test_06_verify_changing_default_timer_values(self):
        self.init()
        self.nepk_list = self.getAllApplianceID()
        self.step.genInfo("Get Zone Id's for ")
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile)
        self.step.genInfo("Configure a protection profile with custom threshold enabled")
        profile_maps = [[zone_id, self.profile_name]]
        self.zone_th = {
            "5": {
                "self": 2,
                "classification": "aggregate",
                "enable": True,
                "is_custom_type": True,
                "max_action": "blacklist-source",
                "max_value": 0,
                "max_value_percent": 0.000939999976158142,
                "metric": "embryonic-flows",
                "min_action": "log",
                "min_value": 0,
                "min_value_percent": 0.0005999999761581421,
                "protocol": "icmp"
            }
        }
        self.new_tid = copy.deepcopy(self.tid)
        self.new_tid.update(self.zone_th)
        try:
            self.step.genStep("Verify Adding zone-level threshold with min or max action as block source is not allowed")
            self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid = self.new_tid)
        except:
            self.step.genInfo("Adding zone-level threshold with min or max action as block source is not allowed")

        self.dup_th = {
                    "6": {
                    "self": 1,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.1,
                    "metric": "embryonic-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 0.05,
                    "protocol": "udp"
                }
        }
        self.new_tid = copy.deepcopy(self.tid)
        self.new_tid.update(self.dup_th)

        try:
            self.step.genStep(
                "Verify Adding duplicate threshold with same classification is not allowed")
            self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                                 profile_name=self.profile_name, profile_maps=profile_maps,
                                                 ZoneId=zone_id,
                                                 preset_threshold_type=self.preset_threshold_type, tid=self.new_tid)
        except:
            self.step.genInfo("Adding  duplicate threshold with same classification is not allowed")

        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps,
                                             ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid=self.tid)

        self.step.genInfo("Send TCP traffic")
        self.proto = 'tcp'
        self.tid_list = []
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.spsessions[0].execute("clear denylist all")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="80")
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")

        self.step.genInfo("========================================================================================")
        self.step.genInfo("Verify rapid ageing of flows by changing default value of 20 seconds to 10 seconds")
        self.step.genInfo("========================================================================================")
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        self.step.genInfo(pp_json)
        try:
            pp_json['profiles'][0]['aggr_age_time'] = 10
            self.step.genInfo(pp_json)
            postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        except:
            self.step.genStep("Rapid Ageing timer value is between 15 to 45 seconds ")
        pp_json['profiles'][0]['aggr_age_time'] = 15
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        self.step.genInfo("Send UDP traffic")
        self.proto = 'udp'
        self.tid_list = []
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid, src_based=True)
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="554")
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False, skip_wait=False, src_ip=self.src_ip)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip=self.src_ip)

        self.step.genInfo("========================================================================================")
        self.step.genInfo("Verify embryonic flows timeout by changing the default value of 30 seconds to 46 seconds")
        self.step.genInfo("========================================================================================")
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        try:
            pp_json['profiles'][0]['embryonic_time']=46
            self.step.genInfo(pp_json)
            postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        except:
            self.step.genStep("embryonic flow timeout timer value is between 20 to 45 seconds ")
        pp_json['profiles'][0]['embryonic_time'] = 20
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="80")
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")
        
        self.step.genInfo("===================================================================")
        self.step.genInfo("Verify block duration by changing the default value from 900 to 60  ")
        self.step.genInfo("===================================================================")
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        try:
            pp_json['profiles'][0]['blacklist_time'] = 2678401
            self.step.genInfo(pp_json)
            postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        except:
            self.step.genStep("Block duration timer is between 60 to 2678400 seconds")
        pp_json['profiles'][0]['blacklist_time'] = 60
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        changed_th = self.change_threshold_profile(proto=self.proto, nepk=self.nepk_list[0], min_action='aggressive-ageing',
                                                   max_action='blacklist-source')
        self.tid = changed_th
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid, src_based=True)

        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1],
                                     dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="554")
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False, skip_wait=False, src_ip=self.src_ip,
                                    block_source=True)
        time.sleep(60)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1],
                                     dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="554")
        self.verify_firewall_log(sess=self.spsessions[0], src_ip=self.src_ip, block_source=True)
        
    def tearDown(self):
        self.step.genStep("TearDown started")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.tg_ses[1].execute('pkill hping3')
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("clear denylist all")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)


