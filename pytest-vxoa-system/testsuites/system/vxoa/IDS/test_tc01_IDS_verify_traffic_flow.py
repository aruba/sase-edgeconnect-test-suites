import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc01_IDS_verify_traffic_flow,
    pytest.mark.IDS_sanity
]
class TestIDS1(SystemIDSTemp, TestCase):
    """
    Verify IDS with end to end traffic flow not affected.
    author: srath
    """

    def test_tc01_IDS_verify_traffic_flow(self):
        data = self.get_IDS_rules()
        assert len(data) > 0, "No IDS rules found"
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IDS Inspection',
             'value': "Enabled"
             }
            ]
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))