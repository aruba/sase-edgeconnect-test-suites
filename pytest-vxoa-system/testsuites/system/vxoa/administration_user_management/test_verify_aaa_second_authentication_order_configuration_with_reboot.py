import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_second_authentication_order_configuration_with_reboot
]
class TestVerifyAaaSecondAuthenticationOrderConfigurationWithReboot(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-52655:
    Configuration of Second Authentication Order on the appliance and verification of the configs after appliance reboot
    author: lyang
    """

    def init(self):
        self.reboot_required = True

    def test_verify_aaa_second_authentication_order_configuration_with_reboot(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genStep("Post authentication server via REST")
        self.postAuthenticationByRest()
        self.step.genStep("Configure second Authentication Order with Radius ")
        self.configurAndVerifyAuthenticationOrders(authentication_order=['local', 'radius'])
        self.step.genStep("Configure second Authentication Order with tacacs+ ")
        self.configurAndVerifyAuthenticationOrders(authentication_order=['local', 'tacacs+'])


