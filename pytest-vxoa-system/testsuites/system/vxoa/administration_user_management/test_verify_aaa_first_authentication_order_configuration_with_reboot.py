import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_first_authentication_order_configuration_with_reboot
]
class TestVerifyAaaFirstAuthenticationOrderConfigurationWithReboot(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-52587:
    Configuration of First Authentication Order on the appliance and verification of the configs after appliance reboot
    author: lyang
    """

    def init(self):
        self.reboot_required = True

    def test_verify_aaa_first_authentication_order_configuration_with_reboot(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genStep("Post authentication server via REST")
        self.postAuthenticationByRest()
        self.step.genStep("Configure First Authentication Order with Radius ")
        self.configurAndVerifyAuthenticationOrders(authentication_order=['radius', 'local'])
        self.step.genStep("Configure First Authentication Order with tacacs+ ")
        self.configurAndVerifyAuthenticationOrders(authentication_order=['tacacs+', 'local'])


