import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_39_verify_stateful_icmp,
    pytest.mark.icmp_threshold
]
class Test_39_Verify_Stateful_ICMP(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_39_Verify_Stateful_ICMP
    author: Srajappa
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Basic Funtionality test of Stateful ICMP flows and make sure the icmp reply without requests are dropped
    Steps:
    1. Configure FPP with stateful icmp enabled.
    2. Send ICMP error attacks and verify these traffics are dropped.
    Testcases Covered:
    1. Verify enable/disable Stateful ICMP.
    2. Verify Stateful ICMP with destination unreachable packets.
    3. Verify Stateful ICMP with port unreachable packets.
    4. Verify Stateful ICMP with fragmentation needed packets.
    5. Verify Stateful ICMP with time exeeded packets.
    6. Verify Stateful ICMP with redirect messages.
    7. Verify Stateful ICMP with parameter problem messages.
    8. Verify Stateful ICMP with router advertisement messages.
    9. Verify Stateful ICMP with router solicitation messages.
    10. Verify ICMP reply packets are dropped without request flow.
    11. Verify ICMP error messages without request flow.
    12. Verify with unknow ICMP packet.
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
                    "metric": "concurrent-flows",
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

    def test_39_verify_stateful_icmp(self):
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

        self.step.genInfo("============================")
        self.step.genInfo("Verify enable  Stateful ICMP")
        self.step.genInfo("============================")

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
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        assert_true(pp_json['profiles'][0]['icmp_verify'])

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with destination unreachable packets.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='destination_unreachable',proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0],err_type="err req not found",src_seg="Default", src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with protocol unreachable packets.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='protocol_unreachable', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="err req not found", src_seg="Default",
                                      src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with port unreachable packets.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='port_unreachable', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="err req not found", src_seg="Default",
                                      src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with fragmentation needed packets.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='fragmentation_needed', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="err req not found", src_seg="Default",
                                      src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with time exceeded packets.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='til_exceeded', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="err invalid pkt len", src_seg="Default",
                                      src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with Redirect messages.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='redirect', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="err invalid pkt len", src_seg="Default",
                                      src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with Parameter problem.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='parameter_problem', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="err invalid pkt len", src_seg="Default",
                                      src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with Router advertisement.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='router_adverstisement', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="info reply seen first", src_seg="Default",
                                      src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with Unknown type.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='unknown', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="unknown type error", src_seg="Default",
                                      src_zone="Default")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genInfo("============================")
        self.step.genInfo("Verify disable Stateful ICMP")
        self.step.genInfo("============================")
        pp_json['profiles'][0]['icmp_verify'] = False
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0],pp_json)
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        assert_equal(pp_json['profiles'][0]['icmp_verify'],False)

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with port unreachable packets.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='port_unreachable', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="err req not found", src_seg="Default",
                                      src_zone="Default",enabled=False)
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with Router advertisement.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='router_adverstisement', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="info reply seen first", src_seg="Default",
                                      src_zone="Default",enabled=False)
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

        self.step.genStep("==========================================================")
        self.step.genStep("Verify Stateful ICMP with Unknown type.")
        self.step.genStep("==========================================================")

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=dst_ip,
                                     t_type="stateful_icmp", err_code='unknown', proto=self.proto)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], err_type="unknown type error", src_seg="Default",
                                      src_zone="Default",enabled=False)
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.spsessions[0].execute("clear ddos stats")

    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
