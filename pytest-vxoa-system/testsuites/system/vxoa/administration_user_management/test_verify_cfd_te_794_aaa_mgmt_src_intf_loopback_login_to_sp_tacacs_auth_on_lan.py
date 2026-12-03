import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_cfd_te_794_aaa_mgmt_src_intf_loopback_login_to_sp_with_tacacs_server_authentication_on_lan
]
class TestVerifyCfdTe794AaaMgmtSrcIntfloopbackLoginToSpWithTacacsServerAuthenticationOnLan(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-60416: CFD TE-794, Config loopback interface for RADIUS/TACACS+ on management services as source interface and
    verify TACACS+ authentication when Servers are reachable on LAN interfaces
    features: tacacs+, aaa authentication, loopback, management services
    author: npadala
    """

    def init(self):
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', None, 'local']
        self.host = self.tga_eth1
        self.auth_port = 49
        self.auth_type = 'pap'
        self.test_server = self.tga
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
        self.loopback_interface = self.drive_data['loopback_interface'][0]
        self.loopback_ip = self.drive_data['loopback_ip'][1]

    def test_verify_cfd_te_794_aaa_mgmt_src_intf_loopback_login_to_sp_with_tacacs_server_authentication_on_lan(self):
        self.createLoopbackInterface(self.sps[0], self.loopback_interface, self.loopback_ip)
        self.changeAAASrcInterface(self.sps[0], self.loopback_interface)
        self.systemVxoaUserAuthAAATemp()
        self.postAuthenticationByRest()
        self.step.genStep("Verify SSH login with correct login/password")
        self.verifySSHLoginWithCorrectLoginAccount()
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
        self.changeAAASrcInterface(self.sps[0])
        self.deleteLoopbackInterface(self.sps[0], self.loopback_interface)
