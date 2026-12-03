import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_authorization_default_group_configuration_with_reboot
]
class TestVerifyAaaAuthorizationDefaultGroupConfigurationWithReboot(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-52739:
    Configuration of Authorization "Default Group" on the appliance and verification of the configs after appliance reboot
    author: lyang
    """

    def init(self):
        self.reboot_required = True
        self.default_group = self.authorization_info_deault_group[1]

    def test_verify_aaa_authorization_default_group_configuration_with_reboot(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genInfo(self.default_group)
        self.step.genStep("Configure Default Group for Authorization")
        self.postAuthenticationByRest()
        time.sleep(3)
        self.step.genStep("Verify the Default Group is successfully changed")
        self.verifyAuthorizationDefaultGroupByRest(default_group=self.default_group)
        self.step.genStep("Reboot applicance")
        if self.reboot_required:
            self.rebootAppliance(sp_num=0)
        self.step.genStep("Verify the Default Group configs is retained across reboots")
        self.verifyAuthorizationDefaultGroupByRest(default_group=self.default_group)



