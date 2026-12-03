import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_01_nonInternetTraffic_HA
]
class Test01nonInternetTrafficHA(SystemVrfPassThroughTunnelTemp,TestCase):
    """
    VXOA-57555-
    author: Natasha
    Send Non-Internet traffic from TGA to TGB through default Seg
    Verify flow : Seg - Default
                  Traffic Takes overlay
                  ecva is selected as Master
    Note: Run test_00_aa_vrf_passthrough_usecases_setup before running this TC indivisualy
          for initial setup.
    """
    def before(self):
        pass

    def test_01_nonInternetTraffic_HA(self):
        self.before()

        self.step.genStep("Reset flows before sending Traffic")
        self.resetFlows()

        self.step.genStep("Send non-internet traffic from tga to tgb")
        self.sendallTraffic(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'],
                            src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

        self.step.genStep("Expected flow")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': 'Default (0)'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': 'Default (0)'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Testol01'
             }
        ]
        self.step.genStep("Verifying flows")
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], sp=self.sp1, port='0', multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Abort Traffic")
        self.abortTraffic()




