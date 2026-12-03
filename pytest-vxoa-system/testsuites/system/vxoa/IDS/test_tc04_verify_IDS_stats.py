import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc04_verify_IDS_stats,
    pytest.mark.IDS_sanity
]
class TestIDS4(SystemIDSTemp, TestCase):
    """
    Verify IDS stats.
    author: srath
    """
    def test_tc04_verify_IDS_stats(self):
        self.delete_suricata_stats()
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1)
        self.check_suricata_stats(sp=self.ids_sps_name[0], expected_pattern="capture.kernel_drops", pattern_present=False)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        self.check_suricata_stats(sp=self.ids_sps_name[0], expected_pattern="capture.kernel_drops", pattern_present=False)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, udp_ports=[self.ports[0]])
        self.check_suricata_stats(sp=self.ids_sps_name[0], expected_pattern="capture.kernel_drops", pattern_present=False)