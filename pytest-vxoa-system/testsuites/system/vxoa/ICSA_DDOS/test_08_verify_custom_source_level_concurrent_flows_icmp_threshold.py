import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_08_verify_custom_source_level_concurrent_flows_icmp_threshold,
    pytest.mark.icmp_threshold
]
class Test_08_Verify_Custom_Source_Level_Concurrent_Flows_ICMP_Threshold(Systemvxoaicsaddos,TestCase):

    """
    VXOA-00XX: Test_08_Verify_Custom_Source_Level_Concurrent_Flows_ICMP_Threshold
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify source level custom threshold with concurrent ICMP flows.
    Steps:
    1. Configure FPP
    2. Verify source level concurrent flows with different classification, metrics and log actions
    Testcase Covered:
    1. Verify custom source level concurrent flows for ICMP protocol threshold with min action as log and max action a log.
    2. Verify custom source level concurrent flows for ICMP protocol threshold by changing the min action as log and max action a rapid ageing.
    3. Verify custom source level concurrent flows for ICMP protocol threshold with min action as rapid aging and max action as drop excess.
    4. Verify custom source level concurrent flows for ICMP protocol threshold by changing the min action as log and max action as block source.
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
                    "classification": "aggregate",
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
                    "classification": "source-ip",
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
                    "max_value_percent": 50,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 25,
                    "protocol": "ip"
                },
                "4": {
                    "self": 4,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 0.00109976158142,
                    "metric": "concurrent-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.000599999761581421,
                    "protocol": "all"
                }
            }
        self.proto = 'icmp'
        pass

    def before(self):
        pass

    def test_08_verify_custom_source_level_concurrent_flows_icmp_threshold(self):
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

        self.step.genInfo(
            "======================================================================================================================")
        self.step.genInfo(
            "Verify custom Source level concurrent flows for ICMP protocol threshold with min action as rapid ageing and max action as drop excess.")
        self.step.genInfo(
            "======================================================================================================================")

        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid=self.tid)
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid, src_based=True)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        dst_ip = copy.deepcopy(self.dst_ip)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="flood", proto=self.proto)

        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False, src_ip=self.src_ip, skip_wait=True,
                                    proto="icmp")

        self.verify_firewall_log(sess=self.spsessions[0], src_ip=self.src_ip)

        self.tg_ses[1].execute('pkill hping3')
        self.spsessions[0].execute("clear ddos stats")

        self.step.genInfo(
            "======================================================================================================================")
        self.step.genInfo(
            "Verify custom Source level concurrent flows for ICMP protocol threshold by changing the min action as log and max action as rapid ageing.")
        self.step.genInfo(
            "======================================================================================================================")

        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        changed_th = self.change_threshold_profile(proto=self.proto, nepk=self.nepk_list[0], min_action='log',
                                                   max_action='aggressive-ageing')
        self.tid = changed_th
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid, src_based=True)

        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1],
                                     dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto)

        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False, src_ip=self.src_ip, skip_wait=True,
                                    proto="icmp")

        self.verify_firewall_log(sess=self.spsessions[0], src_ip=self.src_ip)
        self.tg_ses[1].execute('pkill hping3')
        self.spsessions[0].execute("clear ddos stats")

        self.step.genInfo(
            "======================================================================================================================")
        self.step.genInfo(
            "Verify custom Source level concurrent flows for ICMP protocol threshold with min action as rapid aging and max action as drop excess.")
        self.step.genInfo(
            "======================================================================================================================")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        changed_th = self.change_threshold_profile(proto=self.proto, nepk=self.nepk_list[0], min_action='aggressive-ageing',
                                                   max_action='drop-excess')
        self.tid = changed_th
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid, src_based=True)

        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1],
                                     dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto)
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False, src_ip=self.src_ip, skip_wait=True,
                                    proto="icmp")

        self.verify_firewall_log(sess=self.spsessions[0], src_ip=self.src_ip)
        self.tg_ses[1].execute('pkill hping3')
        self.spsessions[0].execute("clear ddos stats")

        self.step.genInfo(
            "======================================================================================================================")
        self.step.genInfo(
            "Verify custom Source level concurrent flows for ICMP protocol threshold with min action as log and max action as block source")
        self.step.genInfo(
            "======================================================================================================================")

        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        changed_th = self.change_threshold_profile(proto=self.proto, nepk=self.nepk_list[0], min_action='blacklist-source',
                                                   max_action='log')
        self.tid = changed_th
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid, src_based=True)

        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1],
                                     dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto)

        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False, src_ip=self.src_ip, skip_wait=True,
                                    proto="icmp", block_source=True)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1],
                                     dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip=self.src_ip, block_source=True)
        self.tg_ses[1].execute('pkill hping3')
        self.spsessions[0].execute("clear ddos stats")

    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)