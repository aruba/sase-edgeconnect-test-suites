import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_TE_1477_aaa_third_authentication_order_local_tacacs_radius_with_reboot
]
class TestVerifyTE1477AaaThirdAuthenticationOrderLocalTacacsRadiusWithReboot(SystemVxoaUserAuthAAATemp, TestCase):

    """
    Configuration of Third Authentication Order on the appliance and verification of the configs after appliance reboot
        First Authentication Order: Local
        Second Authentication Order: Tacacs+
        Third Authentication Order: Radius
    author: nikhitha
    """

    def init(self):
        self.reboot_required = True

    def test_verify_TE_1477_aaa_third_authentication_order_local_tacacs_radius_with_reboot(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genStep("Post authentication server via REST")
        self.postAuthenticationByRest()
        self.step.genStep("Configure third Authentication Order with Local-Tacacs+-Radius")
        self.configurAndVerifyAuthenticationOrders(authentication_order=['local', 'tacacs+', 'radius'])
