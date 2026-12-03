import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_radius_server_authentication_on_wan
]
class TestVerifyAaaLoginToApplicanceWithRadiusServerAuthenticationOnWan(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-53078:
    Verification of Radius authentication when Servers are reachable on Wan interfaces
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['radius']
        self.authentication_order = ['radius', None, 'local']
        self.test_server = self.wanemsession
        self.orig_key = 'testing123'
        self.test_key = 'test@123'
        self.server_configuration = {
            "radius":
                [
                    {"host": self.wanem1_eth1, "auth_port": 1812, "key": self.orig_key, "timeout": 3,
                     "retransmit": 1}
                ],
            "tacacs": []
        }
        self.is_default_key = True

    def test_verify_aaa_login_to_appliance_with_radius_server_authentication_on_wan(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genStep("Set RADIUS server default keys")
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()
        self.step.genInfo("Change key to test key and verify ssh login")
        self.server_configuration = {
            "radius":
                [
                    {"host": self.wanem1_eth1, "auth_port": 1812, "key": self.test_key, "timeout": 3,
                     "retransmit": 1}
                ],
            "tacacs": []
        }

        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.test_key)
        self.is_default_key = False
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()
        self.step.genInfo("Change key to original key and verify ssh login")
        self.server_configuration = {
            "radius":
                [
                    {"host": self.wanem1_eth1, "auth_port": 1812, "key": self.orig_key, "timeout": 3,
                     "retransmit": 1}
                ],
            "tacacs": []
        }
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.is_default_key = True
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()

    def tear_down(self):
        if not self.is_default_key:
            self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        else:
            pass
