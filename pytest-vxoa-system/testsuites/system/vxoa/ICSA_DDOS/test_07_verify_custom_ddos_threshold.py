import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_07_verify_custom_ddos_threshold
]
class Test_07_Verify_Custom_DDOS_Threshold(Systemvxoaicsaddos,TestCase):

    """
    VXOA-00XX: Test_07_Verify_Custom_DDOS_Threshold
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify custom threshold with adding mulitple thresholds with different classification.
    Steps:
    1. Configure FPP
    2. Verify traffic with different classification, metrics and log actions
    Testcase Covered:
    1. Verify the zone level custom threshold functionality with TCP traffic
    2. Verify the source level custom threshold functionality with UDP traffic
    3. Verify the zone level custom threshold functionality with ICMP traffic
    4. Verify the zone level custom threshold functionality with IP traffic
    5. Verify the source level threshold is kicking in for the config that is set foe all protocols
    6. Verify custom threshold with deleting a threshold.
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
                    "metric": "new-flows",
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
                    "metric": "new-flows",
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
                    "max_action": "log",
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

    def test_07_verify_custom_ddos_threshold(self):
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
        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid = self.tid)

        self.step.genInfo("Send TCP traffic")
        self.proto = 'tcp'
        self.tid_list = []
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


        self.step.genInfo("Send UDP traffic")
        self.proto = 'udp'
        self.tid_list = []
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="554")
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False, skip_wait=False, src_ip=self.src_ip)

        self.verify_firewall_log(sess=self.spsessions[0], src_ip=self.src_ip)

        self.step.genInfo("Send ICMP traffic")
        self.proto = 'icmp'
        self.tid_list = []
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        protection_profile_json=getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        for tid in protection_profile_json['profiles'][0]['tid']:
            if protection_profile_json['profiles'][0]['tid'][tid]['protocol'] == 'all':
                protection_profile_json['profiles'][0]['tid'][tid]['max_value_percent'] = 0.0009399999976158142
                protection_profile_json['profiles'][0]['tid'][tid]['min_value_percent'] = 0.0005999999761581421
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile_json)
        time.sleep(10)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto)
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")


        self.step.genInfo("Send IP traffic")
        self.proto = 'ip'
        self.tid_list = []
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto)
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")

        self.step.genInfo("Verify custom threshold with deleting a threshold")
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        time.sleep(10)
        for tid in pp_json['profiles'][0]['tid']:
            if pp_json['profiles'][0]['tid'][tid]['protocol'] == 'tcp':
                pp_json['profiles'][0]['tid'].pop(tid)
                break
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        time.sleep(20)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto)
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.tg_ses[1].execute('pkill hping3')

    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
















