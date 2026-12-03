import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_IDS,
    pytest.mark.test_tc08_IDS_verify_traffic_flow_Non_default_Default_zone_with_vrf
]
class TestIDS8(SystemIDSTemp, TestCase):
    """
    Verify IDS with end to end traffic flow from Non-default to default with vrf.
    author: srath
    """

    def test_tc08_IDS_verify_traffic_flow_Non_default_Default_zone_with_vrf(self):
        try:
            self.add_segments()
            self.enableSubnetSharing_vrf(self.sps)
            self.enable_e2e_zbf()
            self.update_deployment_profile_vrf(sp=self.sp1, all_update=False, zone_update=True, interfaces=[self.ids_zone[1]], zones=[self.ids_zone[0]], vrfs=[self.ids_vrf[0]])
            self.addSecurityPolicy_vrf(src_zone=self.ids_zone[0], dst_zone="Default", src_segment=self.ids_vrf[0],
                                       dst_segment="Default", action="inspect")
            data = self.get_IDS_rules()
            assert len(data) > 0, "No IDS rules found"
            self.addSecurityPolicy_vrf(src_zone=self.ids_zone[0], dst_zone="Default", src_segment=self.ids_vrf[0], dst_segment="Default", action="inspect")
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
        finally:
            self.update_deployment_profile_vrf(sp=self.sp1, all_update=False, zone_update=True, interfaces=[self.ids_zone[1]], zones=['Default'], vrfs=['Default'])
            self.delete_segments()
            self.disable_vrf()