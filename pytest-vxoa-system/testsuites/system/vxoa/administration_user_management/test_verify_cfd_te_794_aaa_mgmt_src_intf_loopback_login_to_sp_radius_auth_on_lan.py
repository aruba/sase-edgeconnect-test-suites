import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_cfd_te_784_aaa_mgmt_src_intf_login_to_sp_with_radius_server_authentication_on_lan
]
class TestVerifyCfdTe94AaaMgmtSrcIntfLoopbackLoginToSpWithRadiusServerAuthenticationOnLan(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-60412: CFD TE-794, Config loopback interface for RADIUS/TACACS+ on management services as source interface and
    verify Radius authentication when Servers are reachable on LAN interfaces
    features: radius, aaa authentication, loopback, management services
    author: npadala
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
        self.loopback_interface = self.drive_data['loopback_interface'][0]
        self.loopback_ip = self.drive_data['loopback_ip'][1]

    def test_verify_cfd_te_784_aaa_mgmt_src_intf_login_to_sp_with_radius_server_authentication_on_lan(self):
        self.createLoopbackInterface(self.sps[0], self.loopback_interface, self.loopback_ip)
        self.changeAAASrcInterface(self.sps[0], self.loopback_interface)
        self.step.genStep("Add route on TGA to loopback ip of SPA")
        self.tga.execute("ip route add %s/32 via %s" % (self.loopback_ip, self.spa_lan0))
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
        self.changeAAASrcInterface(self.sps[0])
        self.deleteLoopbackInterface(self.sps[0], self.loopback_interface)
