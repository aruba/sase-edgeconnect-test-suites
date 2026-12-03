import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_auth_type_pap_configured_via_orc
]
class TestVerifyAaaLoginToApplicanceWithTacacsServerAuthenticationAndAuthTypePapConfiguredViaOrc(SystemVxoaUserAuthAAATemp,
                                                                                 TestCase):
    """
    VXOA-52799:
    Verification of login to Appliance with TACACS+ Server authentication with Auth Type "pap"
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', 'local']
        self.server_configuration = {
            "radius": [],
            "tacacs": [{"host": self.wanem_mgmt_addr, "auth_port": 49, "auth_type": 'pap', "key": 'SP@123',
                        "timeout": 3, "retransmit": 1}]
        }
        self.postAuthenticationByGmsRest = True

    def test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_auth_type_pap_configured_via_orc(self):
        self.systemVxoaUserAuthAAATemp()
        self.verifySSHLoginWithDifferentServers()



