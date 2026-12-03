import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_change_ids_to_ips_inline
]
class TestChangeIdsToIpsInline(SystemVxoaIDSIPSTemp, TestCase):
    """
    Change from IDS Only to IPS Inline with default signature profile and verify end to end traffic flow is not affected.
    VXOA-XXXXX 
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IDS"
      2. Apply "Default" signature profile to appliances
      3. Verify that IDS/IPS mode is actually set to "IDS"
      4. Add security policy entry on sp1 for src_zone="Default", dst_zone="Default" and action set to "inspect"
      5. Send https traffic to internet
      6. Verify flow details to check that flow field "IDS Inspection" value is "Enabled"
      7. Stop internet traffic
      8. Start sdwan traffic to reach remote tg nehind peer appliance
      9. Verify flow details to check that flow field "IDS Inspection" value is "Enabled"
     10. Change the IDS/IPS mode to "IPS Inline"
     11. Repeat steps 5 to 9 to verify IPS Inline mode
    """

    def init(self):
        pass

    def test_change_ids_to_ips_inline(self):
        self.apply_ids_ips(mode='ids')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ids')
        #self.verify_appliance_signature_profile(profile="Default")
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IDS Inspection',
             'value': "Enabled"
             }
            ]
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        self.flow_index = -1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        tgs = createSpecificTgInfos(self.traffic_src1, 'full')
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall curl")
        self.spsessions[0].execute('active-flows reset-all')
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall iperf")
        self.spsessions[0].execute('active-flows reset-all')

        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_inline')
        #self.verify_appliance_signature_profile(profile="Default")
        #self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
             }
            ]
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        tgs = createSpecificTgInfos(self.traffic_src1, 'full')
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall curl")
        self.spsessions[0].execute('active-flows reset-all')
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall iperf")
        self.spsessions[0].execute('active-flows reset-all')
