import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_ids_default_profile_e2e_traffic
]
class TestIdsDefaultProfileE2ETraffic(SystemVxoaIDSIPSTemp, TestCase):
    """
    Enable IDS Only and verify its enabled with default signature profile is updated and end to end traffic flow is not affected.
    VXOA-XXXXX Test IDS with default profile and end-to-end traffic
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IDS"
      2. Apply "Default" signature profile to appliances
      3. Verify that IDS/IPS mode is actually set to "IDS"
      4. Verify that applied signature profile is actually "Default"
      5. Add security policy entry on sp1 for src_zone="Default", dst_zone="Default" and action set to "inspect"
      6. Send https traffic to internet
      7. Verify flow details to check that flow field "IDS Inspection" value is "Enabled"
      8. Send sdwan traffic to peer appliance
      9. Verify flow details to check that flow field "IDS Inspection" value is "Enabled"
     10. Set IDS/IPS mode to "disabled"
     11. Send https traffic to internet
     12. Verify flow details to check that flow field "IDS Inspection" value is "Disabled: (IDS Disabled)"
     13. Send sdwan traffic to peer appliance
     14. Verify flow details to check that flow field "IDS Inspection" value is "Disabled: (IDS Disabled)"
    """

    def init(self):
        pass

    def test_ids_default_profile_e2e_traffic(self):
        self.apply_ids_ips(mode='ids')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ids')
        self.verify_appliance_signature_profile(profile="Default")
        data = self.get_ids_ips_rules()
        assert len(data) > 0, "No IDS rules found"
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IDS Inspection',
             'value': "Enabled"
             }
            ]
        # Always last flow is of interest
        self.flow_index = -1
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
 
        self.apply_ids_ips(mode='disabled')
        self.verify_ids_ips_state(mode='disabled')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IDS Inspection',
             'value': "Disabled: (IDS Disabled)"
             }
            ]
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
