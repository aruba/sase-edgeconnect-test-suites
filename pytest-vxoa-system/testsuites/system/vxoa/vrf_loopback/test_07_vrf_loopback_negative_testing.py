import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
from conftest import assert_not_equal
from conftest import assert_equal
from templates.vxoa.system_vxoa_vrf_loopback import *

pytestmark = [
    pytest.mark.vrf_loopback,
    pytest.mark.test_vrf_loopback_negative_test
]

class TestVrfLoopbackNegativeTest(SystemVxoaVRFLoopback, TestCase):
    """
    VXOA-56320 : Testcase to do Negative testing for VRF Loopback Reachability.
		Keywords:VRF,SDWAN,ZONE,Loopback
    author: Nithya Veluswamy
    """
    def test_VrfLoopbackNegativeTest(self):

        self.init2()

        # --------------------NEGATIVE TESTING - TRYING TO PING LOOPBACK INTERFACE IN VRF GREEN

        self.sendallTraffic(src=self.tg_names[1], src_type='tg', dst_type='internet',
                            internet_ip=self.loopback_ip_map['lo13'], ping=True)

        vrf1 = "Green"

        value1 = vrf1 + ' (' + str(self.vrf_name_id_map[vrf1]) + ')'

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': value1
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': value1
             }
        ]

        assert_false(
            self.verifyFlowDetail(src_ip=self.tgb_ip, dst_ip=self.loopback_ip_map['lo15'], expected_flow_details=
            expected_flow_details, sp=self.sps, port=self.port, multiple_details=True),
            "Negative Testing Failed")

        self.step.genStep("Negative Testing Passed")






















































