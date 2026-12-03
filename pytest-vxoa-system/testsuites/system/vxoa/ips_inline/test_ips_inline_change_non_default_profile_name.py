import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_change_non_default_profile_name
]
class TestIpsInlineChangeNonDefaultProfileName(SystemVxoaIDSIPSTemp, TestCase):
    """
    Rename the profile and verify the traffic with ips inline mode configured.
    VXOA-XXXXX 
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Inline"
      2. Create custom profile profile1
      3. Apply above created custom profile1 to appliances
      4. Add security policy entry on sp1 for src_zone="Default", dst_zone="Default" and action set to "inspect"
      5. Send internet traffic and verify flow details to check that flow field "IPS Mode" value is "Strict"
      6. Send sdwan traffic and verify flow details to check that flow field "IPS Mode" value is "Strict"
      7. Rename profile1 to profile2
      8. Repeat steps 5 and 6
      9. Now, apply default profile to appliances and verify functionality works
     10. Repeat steps 5 and 6
     11. Delete custom profile1 and profile2
    """

    def init(self):
        self.default_profile = "Default"
        self.profile1 = "custom1"
        self.profile2 = "custom2"

    def test_ips_inline_change_non_default_profile_name(self):
        self.apply_ids_ips(mode='ips_inline')
        self.verify_ids_ips_state(mode='ips_inline')
        self.create_signature_profile(profile=self.profile1)
        self.apply_signature_profile_to_appliance(profile=self.profile1)
        self.verify_appliance_signature_profile(profile=self.profile1)
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
             }
        ]
        self.flow_index = -1
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(15)  # Delay for flow entry to be available in the fetched flows list
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2,
                                  port=self.ports[1], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(15)  # Delay for flow entry to be available in the fetched flows list
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1,
                                  multiple_details=True, expected_flow_details=expected_flow_details))

        # Rename profile1 to profile2
        self.create_signature_profile(profile=self.profile2, oldName=self.profile1)
        self.verify_appliance_signature_profile(profile=self.profile2)
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(15)  # Delay for flow entry to be available in the fetched flows list
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2,
                                  port=self.ports[1], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(15)  # Delay for flow entry to be available in the fetched flows list
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1,
                                  multiple_details=True, expected_flow_details=expected_flow_details))

        # Now, apply default profile to appliances and verify functionality works
        self.apply_signature_profile_to_appliance(profile=self.default_profile)
        self.verify_appliance_signature_profile(profile=self.default_profile)
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(15)  # Delay for flow entry to be available in the fetched flows list
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2,
                                  port=self.ports[1], sp=self.sp1, multiple_details=True,
                                  expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(15)  # Delay for flow entry to be available in the fetched flows list
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1,
                                  multiple_details=True, expected_flow_details=expected_flow_details))

    def clear_config(self):
        self.delete_signature_profile(self.profile1)
        self.delete_signature_profile(self.profile2)
