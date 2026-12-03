import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_radius_server_authentication_on_lan
]
class TestVerifyAaaLoginToApplicanceWithRadiusServerAuthenticationOnLan(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-52981:
    Verification of Radius authentication when Servers are reachable on LAN interfaces
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['radius']
        self.authentication_order = ['radius', None, 'local']
        self.test_server = self.tga
        self.host = self.tga_eth1
        self.auth_port = 1812
        self.orig_key = 'testing123'
        self.test_key = 'test@123'
        self.timeout = 3
        self.retransmit = 1
        self.server_configuration = {
            "radius":
                [
                    {"host": self.host, "auth_port": self.auth_port, "key": self.orig_key, "timeout": self.timeout,
                     "retransmit": self.retransmit}
                ],
            "tacacs": []
        }
        self.is_default_key = True

    def test_verify_aaa_login_to_appliance_with_radius_server_authentication_on_lan(self):
        self.systemVxoaUserAuthAAATemp()
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()
        self.step.genInfo("Change key to test key and verify ssh login")
        self.server_configuration = {
            "radius":
                [
                    {"host": self.host, "auth_port": self.auth_port, "key": self.test_key, "timeout": self.timeout,
                     "retransmit": self.retransmit}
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
                    {"host": self.host, "auth_port": self.auth_port, "key": self.orig_key, "timeout": self.timeout,
                     "retransmit": self.retransmit}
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
