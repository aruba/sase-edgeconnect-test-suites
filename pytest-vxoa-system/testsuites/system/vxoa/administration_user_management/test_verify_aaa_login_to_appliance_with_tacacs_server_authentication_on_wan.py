import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_on_wan
]
class TestVerifyAaaLoginToApplicanceWithTacacsServerAuthenticationOnWan(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-53194:
    Verification of TACACS+ authentication when Servers are reachable on WAN interfaces
    author: lyang
    """

    def init(self):
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', None, 'local']
        self.host = self.wanem1_eth1
        self.auth_port = 49
        self.auth_type = 'pap'
        self.test_server = self.wanemsession
        self.orig_key = 'SP@123'
        self.test_key = 'Test@123'
        self.timeout = 3
        self.retransmit = 1
        self.server_configuration = {
            "radius": [],
            "tacacs":
                [
                    {"host": "%s" % self.host, "auth_port": self.auth_port, "auth_type": self.auth_type,
                     "key": self.orig_key, "timeout": self.timeout, "retransmit": self.retransmit}
                ]
        }
        self.is_default_key = True

    def test_verify_aaa_login_to_appliance_with_tacacs_server_authentication_on_wan(self):
        self.systemVxoaUserAuthAAATemp()
        self.step.genStep("Set tacacs+ server default keys")
        self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()
        self.auth_type = 'ascii'
        self.server_configuration = {
            "radius": [],
            "tacacs":
                [
                    {"host": "%s" % self.host, "auth_port": self.auth_port, "auth_type": self.auth_type,
                     "key": self.test_key, "timeout": self.timeout, "retransmit": self.retransmit}
                ]
        }
        self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.test_key)
        self.is_default_key = False
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()
        self.auth_type = 'pap'
        self.server_configuration = {
            "radius": [],
            "tacacs":
                [
                    {"host": "%s" % self.host, "auth_port": self.auth_port, "auth_type": self.auth_type,
                     "key": self.orig_key, "timeout": self.timeout, "retransmit": self.retransmit}
                ]
        }
        self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.is_default_key = True
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()

    def tear_down(self):
        if not self.is_default_key:
            self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.orig_key)
        else:
            pass
