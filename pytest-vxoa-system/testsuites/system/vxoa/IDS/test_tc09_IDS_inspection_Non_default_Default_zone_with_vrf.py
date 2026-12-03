import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc09_IDS_inspection_Non_default_Default_zone_with_vrf
]
class TestIDS9(SystemIDSTemp, TestCase):
    """
    Verify IDS with inspection from Non-default to default with vrf.
    author: srath
    """

    def test_tc09_IDS_inspection_Non_default_Default_zone_with_vrf(self):
        try:
            #search_pattern = "facebook.com"
            #searcjing for IPV6.
            #Issue: VXOA-62520 when VRF enabled packets captured on suricata are IPv6
            #architectural changes
            #search_pattern = "<redacted-ip>"
            self.add_segments()
            self.enableSubnetSharing_vrf(self.sps)
            self.enable_e2e_zbf()
            self.update_deployment_profile_vrf(sp=self.sp1, all_update=False, zone_update=True,
                                           interfaces=[self.ids_zone[1]], zones=[self.ids_zone[0]],
                                           vrfs=[self.ids_vrf[0]])
            self.addSecurityPolicy_vrf(src_zone=self.ids_zone[0], dst_zone="Default", src_segment=self.ids_vrf[0],
                                       dst_segment="Default", action="inspect")
            sess1 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[0], port='443',
                                        file="auto_output_IDS_HTTP_tap0.pcap")
            sess2 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[1], port='443',
                                        file="auto_output_IDS_HTTP_tap1.pcap")
            sess3 = self.capture_packet(appliance_name=self.ids_sps_name[0], interface=self.ids_tap_int[2], port='443',
                                        file="auto_output_IDS_HTTP_tap4096.pcap")
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
            self.validate_http_traffic()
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
        finally:
            self.update_deployment_profile_vrf(sp=self.sp1, all_update=False, zone_update=True,
                                           interfaces=[self.ids_zone[1]], zones=['Default'], vrfs=['Default'])
            self.delete_segments()
            self.disable_vrf()