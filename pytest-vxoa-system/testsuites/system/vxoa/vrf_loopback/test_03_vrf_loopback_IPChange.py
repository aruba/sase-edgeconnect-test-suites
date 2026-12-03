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
    pytest.mark.test_vrf_loopback_ipchange
]

class TestVrfLoopbackIPChange(SystemVxoaVRFLoopback, TestCase):
    """
    VXOA:56326 : Testcase to check vrf loopback configuration after IP Change.
    author: Nithya Veluswamy
    """
    def test_VrfLoopbackIPChange(self):

        self.init2()

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Yellow'])

        time.sleep(40)

        self.sendallTraffic(src=self.tg_names[0], src_type='tg', dst_type='internet',
                            internet_ip=self.loopback_ip_map['lo16'], ping=True)

        vrf1 = 'Yellow'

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
            self.verifyFlowDetail(src_ip=self.tga_ip, dst_ip=self.loopback_ip_map['lo16'], expected_flow_details=
            expected_flow_details, sp=self.sps, port=self.port, multiple_details=True),
            "Checking lo16 Reachability before IP Change Failed")

        self.tgs[0].execute("killall -9 ping")


        # -------------------------Change IP Address of Interface TC3 - Action & verification

        self.change_vrf_loopback_ip(self.sps, 'lo16', self.new_ip_address[0])

        time.sleep(40)

        self.sendallTraffic(src=self.tg_names[0], src_type='tg', dst_type='internet',
                            internet_ip=self.new_ip_address[0], ping=True)

        assert_true(
            self.verifyFlowDetail(src_ip=self.tga_ip, dst_ip=self.new_ip_address[0], expected_flow_details=
            expected_flow_details, sp=self.sps, port=self.port, multiple_details=True),
            "Checking lo16 Reachability after IP Change Failed")

        self.step.genStep("Checking lo16 new IP Reachability after IP Change Passed")

        self.tgs[0].execute("killall -9 ping")

        time.sleep(10)


















































































































