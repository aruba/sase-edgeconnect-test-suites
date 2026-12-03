import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc05_IDS_verify_inspection_with_vrf,
    pytest.mark.IDS_sanity
]
class TestIDS5(SystemIDSTemp, TestCase):
    """
    Verify IDS inspection with vrf enabled by checking packet capture in tap interfaces.
    author: srath
    """
    def test_tc05_IDS_verify_inspection_with_vrf(self):
        try:
            #search_pattern = "facebook.com"
            #searcjing for IPV6.
            #Issue: VXOA-62520 when VRF enabled packets captured on suricata are IPv6
            #architectural changes
            #search_pattern = "<redacted-ip>"
            self.add_segments()
            self.enableSubnetSharing_vrf(self.sps)
            self.enable_e2e_zbf()
            self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default", action="inspect")

            sess1 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[0], port='443',
                                        file="auto_output_IDS_HTTP_tap0.pcap")
            sess2 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[1], port='443',
                                        file="auto_output_IDS_HTTP_tap1.pcap")
            sess3 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[2], port='443',
                                        file="auto_output_IDS_HTTP_tap4096.pcap")
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url1)
            self.validate_http_traffic()
            time.sleep(10)
            self.stop_capture_packet(tcpdump_session=sess1)
            self.stop_capture_packet(tcpdump_session=sess2)
            self.stop_capture_packet(tcpdump_session=sess3)
            ###Get VXOA version and decide to check ipv4 or ipv6
            self.vxoa_version = getApplianceVersion(self.spsession[self.sp1['name']], "full")
            if self.vxoa_version.startswith("9.1"):
                search_pattern = self.patterns[1]
            else:  # >=9.2.x.x
                ip = self.get_dst_ip_from_https_log(self.patterns[1])
                ip = [int(i) for i in ip.split(".")]
                search_pattern = '{:x}{:x}:{:x}{:x}'.format(*ip)
            status1 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_HTTP_tap0.pcap")
            status2 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_HTTP_tap1.pcap")
            status3 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_HTTP_tap4096.pcap")
            assert status1 or status2 or status3, "Required packets not found in any tap interface"

            sess4 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[0],
                                        port=self.ports[0], file="auto_output_IDS_TCP_tap0.pcap")
            sess5 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[1],
                                        port=self.ports[0], file="auto_output_IDS_TCP_tap1.pcap")
            sess6 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[2],
                                        port=self.ports[0], file="auto_output_IDS_TCP_tap4096.pcap")

            self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
            time.sleep(10)
            self.stop_capture_packet(tcpdump_session=sess4)
            self.stop_capture_packet(tcpdump_session=sess5)
            self.stop_capture_packet(tcpdump_session=sess6)
            if self.vxoa_version.startswith("9.1"):
                search_pattern = self.patterns[0]
            else:  # >=9.2.x.x
                ip = [int(i) for i in self.patterns[0].split(".")]
                search_pattern = '{:x}{:x}:{:x}{:x}'.format(*ip)
            status4 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_TCP_tap0.pcap")
            status5 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_TCP_tap1.pcap")
            status6 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_TCP_tap4096.pcap")
            assert status4 or status5 or status6, "Required packets not found in any tap interface"

            sess7 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[0],
                                        port=self.ports[1], file="auto_output_IDS_UDP_tap0.pcap")
            sess8 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[1],
                                        port=self.ports[1], file="auto_output_IDS_UDP_tap1.pcap")
            sess9 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[2],
                                        port=self.ports[1], file="auto_output_IDS_UDP_tap4096.pcap")

            self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, udp_ports=[self.ports[1]])
            time.sleep(10)
            self.stop_capture_packet(tcpdump_session=sess7)
            self.stop_capture_packet(tcpdump_session=sess8)
            self.stop_capture_packet(tcpdump_session=sess9)
            status7 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_UDP_tap0.pcap")
            status8 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_UDP_tap1.pcap")
            status9 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=search_pattern,
                                                         pattern_present=True, file="auto_output_IDS_UDP_tap4096.pcap")
            assert status7 or status8 or status9, "Required packets not found in ant tap interface"
        finally:
            self.delete_segments()
            self.disable_vrf()
