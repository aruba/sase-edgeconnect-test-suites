import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc12_IDS_verify_inspection_HA
]
class TestIDS2(SystemIDSTemp, TestCase):
    """
    Verify IDS inspection by checking packet capture in tap interfaces for HA.
    author: srath
    """
    def test_tc12_IDS_verify_inspection_HA(self):
        try:
            self.createHAgroup(appliance1=self.ids_sps_name[0], appliance2=self.ids_sps_name[1])
            self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
            sess1 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[0], port='443', file="auto_output_IDS_HTTP_tap0.pcap")
            sess2 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[1], port='443', file="auto_output_IDS_HTTP_tap1.pcap")
            sess3 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[2], port='443', file="auto_output_IDS_HTTP_tap4096.pcap")

            self.sendallTraffic(src=self.traffic_src2, src_ip=self.flow_src_ip2, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
            self.validate_http_traffic()
            time.sleep(10)
            self.stop_capture_packet(tcpdump_session=sess1)
            self.stop_capture_packet(tcpdump_session=sess2)
            self.stop_capture_packet(tcpdump_session=sess3)
            status1 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[1], pattern_present=True, file="auto_output_IDS_HTTP_tap0.pcap")
            status2 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[1], pattern_present=True, file="auto_output_IDS_HTTP_tap1.pcap")
            status3 = self.find_pattern_captured_tcpdump(appliance_name=self.ids_sps_name[0], pattern=self.patterns[1], pattern_present=True, file="auto_output_IDS_HTTP_tap4096.pcap")
            assert status1 or status2 or status3, "Required packets not found in any tap interface"
        finally:
            self.deleteHAgroup()