import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_TE_1477_aaa_third_authentication_order_local_radius_tacacs_with_reboot
]
class TestVerifyTE1477AaaThirdAuthenticationOrderLocalRadiusTacacsWithReboot(SystemVxoaUserAuthAAATemp, TestCase):

    """
    Configuration of Third Authentication Order on the appliance and verification of the configs after appliance reboot
        First Authentication Order: Local
        Second Authentication Order: Radius
        Third Authentication Order: Tacacs+
    author: nikhitha
    """

    def init(self):
        self.reboot_required = True

    def test_verify_TE_1477_aaa_third_authentication_order_local_radius_tacacs_with_reboot(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genStep("Post authentication server via REST")
        self.postAuthenticationByRest()
        self.step.genStep("Configure third Authentication Order with Local-Radius-Tacacs+ ")
        self.configurAndVerifyAuthenticationOrders(authentication_order=['local', 'radius', 'tacacs+'])
