import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_03_verify_3_way_tcp_attacks_with_non_default_segment
]
class Test_03_Verify_3_way_TCP_Attacks_With_Non_Default_Segment(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_03_Verify_3_way_TCP_Attacks_With_Non_Default_Segment
    author: Srajappa
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify 3way TCP attacks with DDOS Protection Profile on Non-Default Segment
    Steps:
    1. Configure overlay and bringup the tunnels.
    2. Enable segmentation and configure segments.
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
    """
    def init(self):
        self.zones = ["zone1"]
        self.default_zone = "0"
        self.zone_name = "Default"
        self.seg_name = "Blue"
        self.profile_name = "custom_threshold"
        self.security_settings = "3_way"
        self.preset_threshold_type = "strict"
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
        self.tcp_ports = ['5005','5006']
        self.src_ip = self.testbed_params["TG2_DPIP"]
        self.dst_ip = self.testbed_params["TG1_DPIP"]
        self.proto='all'
        self.ol_name = "3_way"

    def test_03_verify_enable_disable_with_non_default_segment(self):

        if self.beyond9200:
            self.vrf_init()
            self.enable_vrf()
            self.add_segments(self.all_segments)
            time.sleep(60)
            self.enableSubnetSharing_vrf(sps=self.sps)
            self.seg_id = self.get_segment_id(segment="Blue")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
        self.nepk_list = self.getAllApplianceID()
        self.step.genStep("Configure overlay")
        self.configInterfaceLabel()
        self.configOverlayManagerProperties()
        self.configACL()
        self.createOverlay()
        self.step.genStep("Overlay is configured and Tunnels are Up")

        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.__enableSubnetSharingAndAddLocal()
        self.step.genStep("Add zones: %s." % self.zone_name)
        self.__addZones(self.zones)
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        # # logger.info(zones_rest)
        self.zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.zones[0]})])
        self.step.genStep("Add zones: lan and wan to zone1")
        self._add_Lan_WAN_Zone(self.zoneid, self.default_zone)
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        self.delete_protection_profile(self.nepk_list[0])
        self.step.genInfo("Get Zone Id's for ")
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Configure a protection profile with strict threshold enabled")
        profile_maps = [[zone_id, self.profile_name]]
        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid=self.tid)
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
        self.spsessions[0].execute('tunbug lr')
        status= getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        logger.info(status)

        self.verify_ddos_profile(sess=self.spsessions[0], security_settings=self.security_settings, src_seg=self.seg_name,
                                 src_zone=self.zone_name, threshold=0, th_status="Enabled", classification='source-ip',
                                   metric='concurrent-flows', proto=self.proto, min_threshold=1, min_action='log',
                                   max_threshold=2, max_action='drop-excess')
        self.step.genInfo("verify show stats command")

        self.step.genStep("Kernel will send Reset packets, we need to drop it for 3 way connection to be established")
        self.step.genInfo("Adding rule to drop the packet on sever TG, here we have client as TGB and server as TGA")
        self.step.genStep("Adding following rule---iptables -A OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP"%(self.testbed_params["TG1_DPIP"],self.testbed_params["TG2_DPIP"]))
        self.tg_ses[0].execute("iptables -A OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP"%(self.testbed_params["TG1_DPIP"],self.testbed_params["TG2_DPIP"]))
        self.tg_ses[1].execute("iptables -A OUTPUT -p tcp --tcp-flags RST RST -j DROP")
        self.tg_ses[1].execute("iptables -L")
        self.step.genStep("Stop firewall service")
        self.tg_ses[0].execute("systemctl stop firewalld")
        self.step.genStep("Send TCP attacks and verify the counter is incremented")
        self.step.genInfo("Start TCP server on tga with ports %s"%self.tcp_ports)
        #self.tg_ses[0].execute("pkill nc")
        for ports in self.tcp_ports:
            self.tg_ses[0].execute("fuser -k %s/tcp" % ports)
            self.tg_ses[0].execute("nc -l -p %s &"%ports)
        self.step.genInfo("Start TCP attack using Scapy tool")
        self.tg_ses[1].execute("python /root/test_scapy_tcp.py %s %s %s"%(self.dst_ip,self.tcp_ports[0],self.tcp_ports[1]))
        time.sleep(10)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0],src_seg=self.seg_name,src_zone= self.zone_name,
                                          err_type="3-way handshake",counter=0)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name,
                                          err_type="non-SYN", counter=0)
        self.verify_icmp_udp_drop_counter(sess=self.spsessions[0], src_seg=self.seg_name, src_zone=self.zone_name,
                                          err_type="RST", counter=0)
        other_drops=self.spsessions[0].execute('tunbug l0')
        self.step.genInfo(other_drops)
        ddos_drops = re.search("DDOS drops\s+:\s+(\d+)",other_drops)
        if ddos_drops:
            ddos_drop_counter = int(ddos_drops.group(1))
            assert_true(ddos_drop_counter >= 10)
        self.seg_id = self.get_segment_id(segment="Default")
        self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
        self.step.genStep(
            "Deleting rule---iptables -D OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.tg_ses[0].execute("iptables -D OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.step.genStep("Stop firewall service")
        self.tg_ses[0].execute("systemctl stop firewalld")


    def __addZones(self, zones):
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i + 50)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def __enableSubnetSharingAndAddLocal(self):
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subents, x), self.sps))

    def _add_Lan_WAN_Zone(self, lan, wan):
        for sp in self.sps:
            self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            # logger.info(self.output)
            if self.output["modeIfs"][0]["ifName"] == "lan0" and self.output["modeIfs"][1]["ifName"] == "wan0":
                self.output["modeIfs"][0]["applianceIPs"][0]["zone"] = lan
                self.output["modeIfs"][1]["applianceIPs"][0]["zone"] = wan
                self.output = appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
                # logger.info(self.output)

            else:
                return False


    def tearDown(self):
        self.step.genStep("TearDown started")
        self.seg_id = self.get_segment_id(segment="Default")
        self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)
        self.step.genStep(
            "Deleting rule---iptables -D OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (
            self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.tg_ses[0].execute("iptables -D OUTPUT -p tcp --tcp-flags RST RST -s %s -d %s -j DROP" % (
        self.testbed_params["TG1_DPIP"], self.testbed_params["TG2_DPIP"]))
        self.step.genStep("Stop firewall service")
        self.tg_ses[0].execute("systemctl stop firewalld")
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
