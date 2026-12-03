import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_with_boost_enabled
]
class TestIpsWithBoostEnabled(SystemVxoaIDSIPSTemp, TestCase):
    """
    Verify ips inline with boost enabled and validate traffic.
    VXOA-XXXXX
    author: lab_user
    Steps:
      1. Enable boost in BIO
      2. Set IDS/IPS mode to "IPS Inline"
      3. Apply Default signature profile to appliances
      4. Add security policy to inspect traffic
      5. Send sdwan traffic to remote tg through peer appliance
      6. Verify flow details to verify flow fields "IPS Mode", "TCP Acceleration Status",
         "Network Memory", "Payload Compression", "Header Compression".
    """

    def init(self):
        pass

    def test_ips_inline_with_boost_enabled(self):
        overlays = self.gmsrest.getOverlays()
        self.overlay_id = str([x for x in overlays if x['name'] == self.BIO][0]['id'])
        data = {"boostTraffic": True}
        self.gmsrest.updateOverlay(self.overlay_id, data)
        self.configureBoostLicenseUnderDeployment(boost=10000)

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
            },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Status',
             'value': "Yes"
            },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Network Memory',
             'value': "Balanced"
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Payload Compression',
             'value': "Yes"
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Header Compression',
             'value': "Yes"
            }
        ]
        self.flow_index = -1
        tgs = createSpecificTgInfos(self.traffic_src1, 'full')
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(2)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall iperf")
        self.spsessions[0].execute('active-flows reset-all')
    
        self.apply_ids_ips(mode='disabled')
        self.verify_ids_ips_state(mode='disabled')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IDS Inspection',
             'value': "Disabled: (IDS Disabled)"
            },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'TCP Acceleration Status',
             'value': "Yes"
            },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Network Memory',
             'value': "Balanced"
            },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Payload Compression',
             'value': "Yes"
            },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Header Compression',
             'value': "Yes"
            }
        ]
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(2)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall iperf")
        self.spsessions[0].execute('active-flows reset-all')
