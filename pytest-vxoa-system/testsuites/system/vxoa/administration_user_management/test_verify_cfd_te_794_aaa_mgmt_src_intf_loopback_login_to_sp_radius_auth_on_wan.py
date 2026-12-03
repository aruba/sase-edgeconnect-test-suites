import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_cfd_te_784_aaa_mgmt_src_intf_login_to_sp_with_radius_server_authentication_on_wan
]
class TestVerifyCfdTe94AaaMgmtSrcIntfLoopbackLoginToSpWithRadiusServerAuthenticationOnWan(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-60414: CFD TE-794, Config loopback interface for RADIUS/TACACS+ on management services as source interface and
    verify Radius authentication when Servers are reachable on WAN interfaces
    features: radius, aaa authentication, loopback, management services
    author: npadala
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
        self.loopback_interface = self.drive_data['loopback_interface'][0]
        self.loopback_ip = self.drive_data['loopback_ip'][1]

    def test_verify_cfd_te_784_aaa_mgmt_src_intf_login_to_sp_with_radius_server_authentication_on_wan(self):
        self.createLoopbackInterface(self.sps[0], self.loopback_interface, self.loopback_ip)
        self.changeAAASrcInterface(self.sps[0], self.loopback_interface)
        self.test_server.execute(
            "ip route add %s via %s dev eth1" % ('.'.join(self.loopback_ip.split('.')[:-1]) + '.0/24', self.spa_wan0))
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
        self.test_server.execute(
            "ip route del %s via %s dev eth1" % ('.'.join(self.loopback_ip.split('.')[:-1]) + '.0/24', self.spa_wan0))
        if not self.is_default_key:
            self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        else:
            pass
        self.changeAAASrcInterface(self.sps[0])
        self.deleteLoopbackInterface(self.sps[0], self.loopback_interface)
