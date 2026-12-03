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
    pytest.mark.test_vrf_loopback_setup
]

class TestVrfLoopbackSetup(SystemVxoaVRFLoopback, TestCase):
    """
    VXOA-56323 : Testcase to setup environment for vrf loopback Feature Test
		Keywords:VRF,SDWAN,ZONE,Loopback
    author: Nithya Veluswamy
    """

    def test_VrfLoopbackSetup(self):

        self.SystemVxoaVRFLoopbackTemp_Setup()
























































