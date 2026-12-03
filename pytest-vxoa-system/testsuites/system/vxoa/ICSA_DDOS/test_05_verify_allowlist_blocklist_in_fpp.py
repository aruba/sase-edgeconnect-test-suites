import lab_credentials
import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_05_verify_allowlist_blocklist_in_fpp
]
class Test_05_Verify_Allowlist_Blocklist_In_FPP(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_05_Verify_Allowlist_Blocklist_In_FPP
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify Allowlist and Blocklist functionality.
    Steps:
    1. Configure Firewall Protection Profile.
    2. Send Traffic and verify the flows.
    3. Configure allowlist and blacklist
    4. Map them to FPP
    5. Verify that traffic from allowed IP is monitored and blacklisted ip's are dropped
    6. Verfiy the behaviour with on the fly removal and addition of IP's to allowlist and blacklist
    Testcase Covered:
    1. Verify allowlist by adding address group.
    2. Verify allowlist by adding IP addresses in the address group.
    3. Verify allowlist by deleting IP addresses in the address group.
    4. Verify allowlist by changing the address group.
    5. Verify blocklist by adding address group.
    6. Verify blocklist by adding IP addresses in the address group.
    7. Verify blocklist by deleting IP addresses in the address group.
    8. Verify blocklist by changing the address group.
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
        self.tgb_eth1_ip = self.getIntfIP(sess=self.tg_ses[1], intf="eth1", cli_type='tgcli')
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
                    "max_value_percent": 1,
                    "metric": "new-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.5,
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
                    "classification": "aggregate",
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
        self.allow_group = "Allow_Group1"
        self.block_group = "Block_Group1"
        self.allowed_ip = [self.tga_eth1_ip,self.tgb_eth1_ip]
        self.blocked_ip = []
        pass

    def before(self):
        pass


    def test_05_verify_allowlist_blocklist_in_fpp(self):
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
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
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

        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.step.genInfo("==============================================================")
        self.step.genInfo("Verify allowlist by adding address group")
        self.step.genInfo("==============================================================")
        self.add_address_group(ag_name=self.allow_group,includedIP=self.allowed_ip,excludedIP=self.blocked_ip)
        pp_json=getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'][0]['whitelist']=self.allow_group
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0],pp_json)
        time.sleep(30)

        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="80")
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")

        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])

        self.step.genInfo("==============================================================")
        self.step.genInfo("Verify blocklist by adding address group")
        self.step.genInfo("Verify allowlist by deleting IP addresses in the address group")
        self.step.genInfo("==============================================================")

        self.add_address_group(ag_name=self.block_group, includedIP=[self.tga_eth1_ip,self.tgb_eth1_ip],
                               excludedIP=[])
        self.add_address_group(ag_name=self.allow_group, includedIP=[(lab_credentials.get('ip_1345'))], excludedIP=self.blocked_ip)
        time.sleep(90)
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'][0]['blacklist'] = self.block_group
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="80")
        time.sleep(60)

        self.verify_ddos_flow(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name, proto="TCP",
                              max_action='None',blacklisted=True, drop_counter = True)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")

        self.step.genInfo("==============================================================")
        self.step.genInfo("Verify blocklist by deleting IP addresses in the address group")
        self.step.genInfo("==============================================================")
        self.add_address_group(ag_name=self.block_group, includedIP=[self.tga_eth1_ip],
                               excludedIP=[])
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        time.sleep(30)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="80")
        time.sleep(30)
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_ddos_flow(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name, proto="TCP",
                              max_action='Log', blacklisted=False, drop_counter = True)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])


        self.add_address_group(ag_name=self.block_group, includedIP=[self.tga_eth1_ip],
                               excludedIP=[])
        self.add_address_group(ag_name=self.allow_group, includedIP=[self.tga_eth1_ip],
                               excludedIP=[self.tgb_eth1_ip])

        self.step.genInfo("==============================================================")
        self.step.genInfo("Verify allowlist and blocklist by changing the address group")
        self.step.genInfo("==============================================================")
        pp_json['profiles'][0]['blacklist'] = self.allow_group
        pp_json['profiles'][0]['whitelist'] = self.block_group
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        time.sleep(30)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="80")
        time.sleep(30)
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_ddos_flow(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name, proto="TCP",
                              max_action='Log', blacklisted=False, drop_counter = True)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])


        pp_json['profiles'][0]['blacklist'] = self.allow_group
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        time.sleep(60)
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="80")
        time.sleep(30)
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action, verify_all=False)
        self.verify_ddos_flow(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name, proto="TCP",
                              max_action='Log', blacklisted=False, drop_counter=True)
        self.verify_firewall_log(sess=self.spsessions[0], src_ip="")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        #pp_json=getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        #self.del_address_group(ag_name=self.block_group)
        #self.del_address_group(ag_name=self.allow_group)

    def tearDown(self):
        self.step.genStep("TearDown started")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        # pp_json=getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        self.del_address_group(ag_name=self.block_group)
        self.del_address_group(ag_name=self.allow_group)

