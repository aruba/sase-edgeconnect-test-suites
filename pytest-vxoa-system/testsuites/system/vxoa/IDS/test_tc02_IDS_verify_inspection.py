import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc02_IDS_verify_inspection,
    pytest.mark.IDS_sanity
]
class TestIDS2(SystemIDSTemp, TestCase):
    """
    Verify IDS inspection by checking packet capture in tap interfaces.
    author: srath
    """
    def test_tc02_IDS_verify_inspection(self):
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        sess1 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[0], port='443', file="auto_output_IDS_HTTP_tap0.pcap")
        sess2 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[1], port='443', file="auto_output_IDS_HTTP_tap1.pcap")
        sess3 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[2], port='443', file="auto_output_IDS_HTTP_tap4096.pcap")

        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        self.validate_http_traffic()
        time.sleep(10)
        self.stop_capture_packet(tcpdump_session=sess1)
        self.stop_capture_packet(tcpdump_session=sess2)
        self.stop_capture_packet(tcpdump_session=sess3)
        status1 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[1], pattern_present=True, file="auto_output_IDS_HTTP_tap0.pcap")
        status2 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[1], pattern_present=True, file="auto_output_IDS_HTTP_tap1.pcap")
        status3 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[1], pattern_present=True, file="auto_output_IDS_HTTP_tap4096.pcap")
        assert status1 or status2 or status3, "Required packets not found in any tap interface"

        sess4 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[0], port=self.ports[0], file="auto_output_IDS_TCP_tap0.pcap")
        sess5 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[1], port=self.ports[0], file="auto_output_IDS_TCP_tap1.pcap")
        sess6 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[2], port=self.ports[0], file="auto_output_IDS_TCP_tap4096.pcap")

        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)
        self.stop_capture_packet(tcpdump_session=sess4)
        self.stop_capture_packet(tcpdump_session=sess5)
        self.stop_capture_packet(tcpdump_session=sess6)
        status4 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[0], pattern_present=True, file="auto_output_IDS_TCP_tap0.pcap")
        status5 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[0], pattern_present=True, file="auto_output_IDS_TCP_tap1.pcap")
        status6 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[0], pattern_present=True, file="auto_output_IDS_TCP_tap4096.pcap")
        assert status4 or status5 or status6, "Required packets not found in any tap interface"

        sess7 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[0], port=self.ports[1], file="auto_output_IDS_UDP_tap0.pcap")
        sess8 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[1], port=self.ports[1], file="auto_output_IDS_UDP_tap1.pcap")
        sess9 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[2], port=self.ports[1], file="auto_output_IDS_UDP_tap4096.pcap")

        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, udp_ports=[self.ports[1]])
        time.sleep(10)
        self.stop_capture_packet(tcpdump_session=sess7)
        self.stop_capture_packet(tcpdump_session=sess8)
        self.stop_capture_packet(tcpdump_session=sess9)
        status7 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[0], pattern_present=True, file="auto_output_IDS_UDP_tap0.pcap")
        status8 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[0], pattern_present=True, file="auto_output_IDS_UDP_tap1.pcap")
        status9 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[0], pattern_present=True, file="auto_output_IDS_UDP_tap4096.pcap")
        assert status7 or status8 or status9, "Required packets not found in ant tap interface"
