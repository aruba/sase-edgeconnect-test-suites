import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_04_verify_3_way_handshake_tcp_attacks_with_default_segment,
    pytest.mark.tcp_threshold
]
class Test_04_Verify_3_Way_Handshake_TCP_Attacks_With_Default_Segment(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_04_Verify_3_Way_Handshake_TCP_Attacks_With_Default_Segment
    author: Srajappa
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify 3way TCP attacks with DDOS Protection Profile on Default Segment
    Steps:
    1. Configure overlay and bringup the tunnels.
    2. Enable segmentation and configure segments map ecva and ecvb to default segments.
    3. Configure FPP with strict 3 -way TCP enforcement
    4. Send TCP attacks from Scapy tool from TGB to TGA
    Testcase Covered:
    1. Verify TCP 3-way with SYN resend.
    2. Verify TCP 3-way with ACK resend.
    3. Verify TCP 3-way with RST after SYN.
    4. Verify TCP 3-way with RST after ACK.
    5. Verify TCP 3-way with SYN-ACK resend.
    6. Verify TCP 3-way with data packets without connection establishment.
    7. Verify TCP 3-way with non-SYN RST packets.
    8. Verify TCP 3-way with non-SYN ACK packets.
    9. Verify TCP 3-way with non-SYN FIN packets.
    10. Verify TCP 3-way with non-SYN PSH and RST packets.
    11. Verify TCP 3-way with sequence number outside of the receive window.
    12. Verify TCP 3-way with segmentation enabled.
    13. Verify TCP 3-way handshake with asymmetric connection.
    14. Verify enable/disable TCP RST attack.
    15. Verify TCP RST attack with SYN-RST from the client to the server.
    16. Verify TCP RST attack with RST for established connections.
    17. Verify TCP RST attack with out of window sequence number.
    18. Verify TCP RST attack with matching sequence number.
    19. Verify TCP RST attach within window sequence number.
    20. Verify TCP RST with segmentation enabled.
    21. Verify with SYN+FIN flags for established connections.
    22. Verify with SYN+RST flags for established connections.
    23. Verify with FIN+RST flags for established connections.
    24. Verify enable/disable of Strict 3-way TCP config.
    25. Verify only TCP 3-way handshake is allowed and other connections are dropped.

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

    def test_04_verify_3_way_handshake_tcp_attacks(self):
        self.init()
        self.spsessions[0].execute('tunbug lr')
        nepk_list = self.getAllApplianceID()
        self.step.genInfo("Get Zone Id's for ")
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % nepk_list[0], protection_profile)
        self.step.genInfo("Configure a protection profile with custom threshold enabled")
        profile_maps = [[zone_id, self.profile_name]]
        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid=self.tid)
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
        self.step.genStep("Kernel will send Reset packets, we need to drop it for 3 way connection to be established")
        self.step.genInfo("Adding rule to drop the packet on sever TG, here we have client as TGB and server as TGA")
        self.step.genStep(
            "Adding following rule---iptables -A OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (
            self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.tg_ses[0].execute("iptables -A OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (
        self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.tg_ses[1].execute("iptables -A OUTPUT -p tcp --tcp-flags RST RST -j DROP")
        self.tg_ses[1].execute("iptables -L")
        self.step.genStep("stop firewall service")
        self.tg_ses[0].execute("systemctl stop firewalld")
        self.step.genStep("Send TCP attacks and verify the counter is incremented")
        self.step.genInfo("Start TCP server on tga with ports %s" % self.tcp_ports)
        #self.tg_ses[0].execute("pkill nc")
        for ports in self.tcp_ports:
            self.tg_ses[0].execute("fuser -k %s/tcp"%ports)
            self.tg_ses[0].execute("nc -l -p %s &" % ports)
        self.step.genInfo("Start TCP attack using Scapy tool")
        self.tg_ses[1].execute(
            "python /root/test_scapy_tcp.py %s %s %s" % (self.dst_ip, self.tcp_ports[0], self.tcp_ports[1]))
        time.sleep(10)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name,
                                          err_type="3-way handshake", counter=1)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name,
                                          err_type="non-SYN", counter=5)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name,
                                          err_type="RST", counter=5)
        other_drops = self.spsessions[0].execute('tunbug l0')
        self.step.genInfo(other_drops)
        ddos_drops = re.search("DDOS drops\s+:\s+(\d+)", other_drops)
        ddos_drop_counter = int(ddos_drops.group(1))
        assert_true(ddos_drop_counter >= 10)
        self.step.genStep(
            "Deleting rule---iptables -D OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (
            self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.tg_ses[0].execute("iptables -D OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (
        self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.step.genStep("Stop firewall service")
        self.tg_ses[0].execute("systemctl stop firewalld")


    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genStep(
            "Deleting rule---iptables -D OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (
            self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.tg_ses[0].execute("iptables -D OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (
        self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.step.genStep("Stop firewall service")
        self.tg_ses[0].execute("systemctl stop firewalld")
        self.step.genStep("Abort traffic in tg's")
        for tg in self.tg_ses:
            self.ping_iperf_abort(src_tg=tg)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")