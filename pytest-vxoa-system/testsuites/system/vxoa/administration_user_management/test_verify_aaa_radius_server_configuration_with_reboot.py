import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_radius_server_configuration_with_reboot
]
class TestVerifyAaaRadiusServerConfigurationWithReboot(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-53537: Configuration of Radius Server(s) on the appliance and verification of the configs after appliance reboot
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['radius']
        self.reboot_required = True

    def test_verify_aaa_radius_server_configuration_with_reboot(self):
        self.systemVxoaUserAuthAAATemp()
        self.configureAndVerifyServers()
