import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_authorization_map_order_configuration_with_reboot
]
class TestVerifyAaaAuthorizationMapOrderConfigurationWithReboot(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-52695:
    Configuration of Authorization "Map Order" on the appliance and verification of the configs after appliance reboot
    author: lyang
    """

    def init(self):
        self.reboot_required = True
        self.map_order = self.authorization_map_order[1]

    def test_verify_aaa_authorization_map_order_configuration_with_reboot(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genInfo(self.map_order)
        self.step.genStep("Configure Map Order for Authorization")
        self.postAuthenticationByRest()
        time.sleep(3)
        self.step.genStep("Verify the map order is successfully changed")
        self.verifyAuthorizationMapOrderByRest(map_order=self.map_order)
        self.step.genStep("Reboot applicance")
        if self.reboot_required:
            self.rebootAppliance(sp_num=0)
        self.step.genStep("Verify the map order configs is retained across reboots")
        self.verifyAuthorizationMapOrderByRest(map_order=self.map_order)



