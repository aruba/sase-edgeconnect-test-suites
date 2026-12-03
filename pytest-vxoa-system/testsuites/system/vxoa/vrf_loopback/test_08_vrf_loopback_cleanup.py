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
    pytest.mark.test_vrf_loopback_cleanup
]

class TestVrfLoopbackCleanup(SystemVxoaVRFLoopback, TestCase):
    """
    VXOA-56331 : Testcase to cleanup environment after vrf loopback Feature Test.
    author: Nithya Veluswamy
    """
    def test_VrfLoopbackCleanup(self):

        self.init2()

        self.base_vrfs = self.vrfs

        self.step.genStep("Change VRF of LAN0 Interface on Deployment Page to Black VRF on both devices")

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps, vrf_id=self.vrf_name_id_map['Default'])

        self.edit_and_post_deployment_profile_lan0_vrf(sp=self.sps_other, vrf_id=self.vrf_name_id_map['Default'])

        self.delete_loopback_interface(sp=self.sps)

        self.delete_segments()

        self.disable_vrf()


