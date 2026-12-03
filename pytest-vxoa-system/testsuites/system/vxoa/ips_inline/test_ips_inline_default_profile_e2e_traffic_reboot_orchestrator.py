import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import gmsCliHelper

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_default_profile_e2e_traffic_reboot_orchestrator
]
class TestIpsDefaultProfileE2ETrafficReboot(SystemVxoaIDSIPSTemp, TestCase):
    """
    Enable ips inline, reboot the orchestartor and verify the traffic.
    VXOA-XXXXX 
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Inline"
      2. Apply "Default" signature profile to appliances
      3. Verify that IDS/IPS mode is actually set to "IPS Inline"
      4. Verify that applied signature profile is actually "Default"
      5. Add security policy entry on sp1 for src_zone="Default", dst_zone="Default" and action set to "inspect"
      6. Send https traffic to internet
      7. Verify flow details to check that flow field "IPS Mode" value is "Strict"
      8. Send sdwan traffic to peer appliance
      9. Verify flow details to check that flow field "IPS Mode" value is "Strict"
     10. Reboot orchestrator
     11. Send https traffic to internet
     12. Verify flow details to check that flow field "IPS Mode" value is "Strict"
     13. Send sdwan traffic to peer appliance
     14. Verify flow details to check that flow field "IPS Mode" value is "Strict"
    """

    def init(self):
        pass

    def reboot_orchestrator(self):
        self.step.genStep("Reboot orchestrator")
        gms_root_password = ApMgmGlobals.getTestbed().GMSs()[0]['root_password']
        gms_cli_session = gmsCliHelper.createGmsCliSession(user="root", password=gms_root_password)
        logging.info("Issue reboot command")
        gms_cli_session.execute_async("reboot")
        time.sleep(30)
        logging.info(gms_cli_session.before)
        logging.info("Re-establish cli session with orchestrator")
        gms_cli_session = gmsCliHelper.createGmsCliSession(user="root", password=gms_root_password)
        gms_cli_session.execute("uptime")
        logging.info(gms_cli_session.before)
        gms_cli_session.execute("/home/gms/gms/gmsadmin status")
        logging.info(gms_cli_session.before)

    def test_ips_inline_default_profile_e2e_traffic_reboot_orchestartor(self):
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile="Default")
        self.addSecurityPolicy_GMS(self.sp1, src_zone="Default", dst_zone="Default", action="inspect")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
             }
            ]
        # Always last flow is of interest
        self.flow_index = -1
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

        #self.step.genStep("Reboot appliance %s" % self.sp1['name'])
        #self.spsessions[0].reboot(rebootTimeout=300)
        self.reboot_orchestrator()

        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall curl")
        self.spsessions[0].execute('active-flows reset-all')
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall iperf")
        self.spsessions[0].execute('active-flows reset-all')
