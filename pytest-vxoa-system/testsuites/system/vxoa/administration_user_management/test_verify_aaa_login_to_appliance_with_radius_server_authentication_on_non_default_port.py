import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_radius_server_authentication_on_non_default_port
]
class TestVerifyAaaLoginToApplicanceWithRadiusServerAuthenticationOnNoneDefaultPort(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-52857:
    Verification of Radius authentication with Server configured on non-default port (other than 1812)
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['radius']
        self.authentication_order = ['radius', 'local']
        self.server_configuration = {
            "radius":
                [
                    {"host": self.wanem2_mgmt_addr, "auth_port": 11812, "key": 'testing123', "timeout": 3,
                     "retransmit": 1}
                ],
            "tacacs": []
        }

    def test_verify_aaa_login_to_appliance_with_radius_server_authentication_on_non_default_port(self):
        self.systemVxoaUserAuthAAATemp()
        self.verifySSHLoginWithDifferentServers()
