import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_auth_type_ascii
]
class TestVerifyAaaLoginToApplicanceWithTacacsServerAuthenticationAndAuthTypeAscii(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-52853:
    Verification of login to Appliance with TACACS+ Server authentication with Auth Type "ascii"
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', 'local']
        self.server_configuration = {
            "radius": [],
            "tacacs": [{"host": self.wanem_mgmt_addr, "auth_port": 49, "auth_type": 'ascii', "key": 'SP@123',
                        "timeout": 3, "retransmit": 1}]
        }

    def test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_auth_type_ascii(self):
        self.systemVxoaUserAuthAAATemp()
        self.verifySSHLoginWithDifferentServers()
