import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Automated,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_46_verify_strict_3way_handshake_invalid_synack,
    pytest.mark.tcp_threshold
]
class Test_46_Verify_Strict_3Way_Handshake_Invalid_SynAck(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_46_Verify_Strict_3Way_Handshake_Invalid_SynAck
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify strict 3 way handshake with invalid second packet i.e client sends a syn and server responds with invalid syn ack.
    Steps:
    1. Configure overlay.
    2. Configure security policy to drop traffic from tga to tgb
    3. Disable end-to-end overlay mapping on ecvb under system information.
    4. Enable FPP on ecva
    5. Send syn from tga and invalid synack from tgb using scapy tool
    6. Verify invalid synack is dropped in ecva by FPP
    Testcase Covered:
    1. Verify strict 3 way handshake with invalid syn ack packet from the server.
    """
    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "custom_threshold"
        self.security_settings="3_way"
        self.preset_threshold_type = "strict"
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tga_eth1_ip = self.getIntfIP(sess= self.tg_ses[0],intf="eth1",cli_type='tgcli')
        self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
        self.classification = copy.deepcopy(self.drive_data['classification'])
        self.metric = copy.deepcopy(self.drive_data['metric'])
        self.protocol = copy.deepcopy(self.drive_data['protocol'])
        self.src_ip = self.testbed_params["TG1_DPIP"]
        self.dst_ip = self.testbed_params["TG2_DPIP"]
        self.tid = {
                "0": {
                    "self": 0,
                    "classification": "source-ip",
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
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 1.399999976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.8999999761581421,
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
                    "max_value_percent": 0.109976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.0599999761581421,
                    "protocol": "all"
                }
            }
        self.proto = 'tcp'
        self.tcp_ports = ['5005', '5006']
        self.ol_name = "3_way"
        pass

    def before(self):
        pass

    def test_46_verify_strict_3way_handshake_invalid_synack(self):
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
                                             preset_threshold_type=self.preset_threshold_type, tid=self.tid)
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
        self.spsessions[0].execute("logging local notice")
        self.spsessions[0].execute("logging feature ddos notice")
        self.spsessions[0].execute('tunbug lr')
        self.cleanup_overlays()
        self.step.genStep("Configure overlay")
        self.configInterfaceLabel()
        self.configOverlayManagerProperties()
        self.configACL()
        self.createOverlay()
        self.step.genStep("Overlay is configured and Tunnels are Up")
        self.step.genStep("Disable End to end overlay mapping on ecvb i.e disable enforce overlay")
        system_config = applianceGetBySp(RestURL.SYSTEM,self.sps[1])
        system_config['enforce_overlay'] = False
        appliancePostBySp(RestURL.SYSTEM,system_config,self.sps[1])

        self.step.genStep("Configure security policies")

        self.sec_map={
            "data": {
                "map1": {
                    "0_0": {
                    "prio": {
                        "65535": {
                            "comment": "",
                            "gms_marked": False,
                            "match": {
                            "acl": ""
                             },
                            "misc": {
                            "rule": "enable",
                            "logging": "disable",
                            "logging_priority": "0"
                            },
                          "set": {
                            "action": "allow"
                          }
                        }
                    }
                }
                }
            },
            "options": {
                "merge": True,
                "templateApply": True
            }
        }
        self.new_acl = {
            "10": {
            "comment": "",
            "gms_marked": False,
            "match": {
            "acl": "",
            "src_ip": self.src_ip+'/32',
            "dst_ip": self.dst_ip+'/32'
            },
            "misc": {
            "rule": "enable",
            "logging": "disable",
            "logging_priority": "0"
            },
            "set": {
            "action": "deny"
            }
            }
        }
        self.sec_map['data']['map1']['0_0']['prio'].update(self.new_acl)
        appliancePostBySp(RestURL.SECURITY_MAPS,self.sec_map,self.sps[1])
        security_map = applianceGetBySp(RestURL.SECURITY_MAPS, self.sps[1])

        self.step.genStep("Enable end to end zones")
        zones_ee = getGmsRestSession(GmsRestURL.ZONES_EE_ENABLE)
        zones_ee['enable'] = True
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE,zones_ee)

        applianceCliToShell(self.spsessions[0])
        self.step.genStep("Send TCP attacks and verify the counter is incremented")
        self.step.genStep("Stop firewall service")
        self.tg_ses[0].execute("systemctl stop firewalld")
        self.tg_ses[1].execute("systemctl stop firewalld")
        self.tg_ses[1].execute("iptables -A OUTPUT -p tcp --tcp-flags RST RST -j DROP")
        self.tg_ses[1].execute("iptables -L")
        self.step.genInfo("Start TCP attack using Scapy tool---send SYN from tga")
        self.tg_ses[0].execute("python /root/test_syn.py %s %s" % (self.src_ip,self.dst_ip))
        time.sleep(5)
        self.step.genInfo("Start TCP attack using Scapy tool --- send SYN ACK from tgb")
        self.tg_ses[1].execute("python /root/test_synack.py %s %s" % (self.dst_ip, self.src_ip))

        time.sleep(10)
        cli_execute = ["> /etc/out.txt",
                       "cat /var/log/messages | grep %s >> /etc/out.txt" % 'tcp_handshake']
        for cmd in cli_execute:
            self.spsessions[0].execute(cmd)
            time.sleep(2)
        self.step.genInfo("Verify the logs are present in firewall /var/log/firewall file")
        firewall_log = self.spsessions[0].execute('cat /etc/out.txt')
        assert_true(firewall_log)
        assert_true(self.src_ip in firewall_log and self.dst_ip in firewall_log)
        applianceShellToCli(self.spsessions[0])

        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name,
                                          err_type="3-way handshake", counter=1)

        other_drops = self.spsessions[0].execute('tunbug l0')
        self.step.genInfo(other_drops)
        ddos_drops = re.search("DDOS drops\s+:\s+(\d+)", other_drops)
        ddos_drop_counter = int(ddos_drops.group(1))
        assert_true(ddos_drop_counter >= 1)
        self.flowdetails = self.getFlowDetailRest(self.src_ip, self.dst_ip, '43325', self.sps[0])
        Errorcode=self.flowdetails['General']['Firewall Protection']['Error Codes']
        self.step.genInfo("DDOS error seen %s"%Errorcode)
        assert_true('Invalid packets for strict 3-way tcp drop' in Errorcode)
        self.tg_ses[0].execute("systemctl stop firewalld")
        self.tg_ses[1].execute("systemctl stop firewalld")

    def tearDown(self):
        self.step.genStep("Start teardown")
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile)
        self.step.genStep("Re-enable End to end overlay mapping on ecvb i.e disable enforce overlay")
        system_config = applianceGetBySp(RestURL.SYSTEM, self.sps[1])
        system_config['enforce_overlay'] = True
        appliancePostBySp(RestURL.SYSTEM, system_config, self.sps[1])
        self.cleanup_overlays()
        applianceRestDeleteBySp(RestURL.DELETE_SECURITY_MAPS %('map1','0_0'), self.sps[1])
        self.spsessions[0].execute('tunbug lr')






