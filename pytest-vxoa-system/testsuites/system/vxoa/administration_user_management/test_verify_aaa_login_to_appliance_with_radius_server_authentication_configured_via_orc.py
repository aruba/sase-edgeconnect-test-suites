import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_radius_server_authentication_configured_via_orc
]
class TestVerifyAaaLoginToApplicanceWithRadiusServerAuthenticationConfiguredViaOrc(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-52747:
    Verification of login to Appliance with Radius Server authentication
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['radius']
        self.authentication_order = ['radius', 'local']
        self.server_configuration = {
            "radius":
                [
                    {"host": self.wanem_mgmt_addr, "auth_port": 1812, "key": 'testing123', "timeout": 3,
                     "retransmit": 1}
                ],
            "tacacs": []
        }
        self.postAuthenticationByGmsRest = True

    def test_verify_aaa_login_to_appliance_with_radius_server_authentication_configured_via_orc(self):
        self.systemVxoaUserAuthAAATemp()
        self.verifySSHLoginWithDifferentServers()
