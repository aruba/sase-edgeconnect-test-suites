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
    pytest.mark.test_vrf_loopback_deleteint
]

class TestVrfLoopbackDeleteInt(SystemVxoaVRFLoopback, TestCase):
    """
    VXOA-56327: Testcase to check vrf loopback configuration after Loopback Intterface Deletion
    author: Nithya Veluswamy
    """
    def test_VrfLoopbackDeleteInt(self):

        self.init2()

        # -------------------------Delete ONE VRF Default & VRF Yellow Loopback Interfaces TC4 - Action & Verification

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Green'])

        time.sleep(40)

        self.sendallTraffic(src=self.tg_names[0], src_type='tg', dst_type='internet',
                            internet_ip=self.loopback_ip_map['lo14'], ping=True)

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

        assert_true(
            self.verifyFlowDetail(src_ip=self.tga_ip, dst_ip=self.loopback_ip_map['lo14'], expected_flow_details=
            expected_flow_details, sp=self.sps, port=self.port, multiple_details=True),
            "Checking lo14 Reachability before loopback Deletion Failed")

        self.delete_loopback_interface(sp=self.sps, loopback_name_list=['lo11', 'lo14'])

        self.tgs[0].execute("killall -9 ping")

        time.sleep(40)

        assert_false(pingCheck(self.tgs[0],self.loopback_ip_map['lo14']),
            "Checking lo14 UnReachability After loopback Deletion Failed")

        self.step.genStep("Checking lo16 UnReachability after loopback Deletion Passed")
































































