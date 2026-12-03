import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_auth_type_pap_non_default_port
]
class TestVerifyAaaLoginToApplicanceWithTacacsServerAuthenticationAndAuthTypePapNonDefaultPort(SystemVxoaUserAuthAAATemp,
                                                                                 TestCase):
    """
    VXOA-52864:
    Verification of TACACS+ authentication with Server configured on non-default port (other than 49)
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', 'local']
        self.server_configuration = {
            "radius": [],
            "tacacs": [{"host": self.wanem2_mgmt_addr, "auth_port": 4949, "auth_type": 'pap', "key": 'SP@123',
                        "timeout": 3, "retransmit": 1}]
        }

    def test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_auth_type_pap_non_default_port(self):
        self.systemVxoaUserAuthAAATemp()
        self.verifySSHLoginWithDifferentServers()



