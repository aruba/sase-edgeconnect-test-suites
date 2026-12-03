import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.systemtest_vxoa_aaa_mini,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_cfd_te_784_aaa_mgmt_src_intf_login_to_sp_with_radius_server_authentication_on_wan_sub_interface
]
class TestVerifyCfdTe94AaaMgmtSrcIntfLoopbackLoginToSpWithRadiusServerAuthenticationOnWanSubInterface(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-60415: CFD TE-794, Config loopback interface for RADIUS/TACACS+ on management services as source interface and
    verify Radius authentication when Servers are reachable on WAN sub interfaces
    features: radius, aaa authentication, loopback, management services
    author: npadala
    """

    def init(self):
        self.server_auth_types = ['radius']
        self.authentication_order = ['radius', None, 'local']
        self.vlan_ip = (lab_credentials.get('ip_2077'))
        self.wan0_vlan_id = 30
        self.wanem1_vlan_ip = (lab_credentials.get('ip_2076'))
        self.test_server = self.wanemsession
        self.host = self.wanem1_vlan_ip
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

    def test_verify_cfd_te_784_aaa_mgmt_src_intf_login_to_sp_with_radius_server_authentication_on_wan_sub_interface(self):
        self.createLoopbackInterface(self.sps[0], self.loopback_interface, self.loopback_ip)
        self.changeAAASrcInterface(self.sps[0], self.loopback_interface)
        self.systemVxoaUserAuthAAATemp()
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deployment_json = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.test_server.execute(
            "ip link add link eth1 name eth1.%d type vlan id %d" % (self.wan0_vlan_id, self.wan0_vlan_id))
        time.sleep(3)
        self.test_server.execute(
            ("ifconfig eth1.%d %s netmask 255.255.255.0") % (self.wan0_vlan_id, self.wanem1_vlan_ip))
        self.test_server.execute(
            "ip route add %s via %s dev eth1.%d" % ('.'.join(self.loopback_ip.split('.')[:-1]) + '.0/24', self.vlan_ip, self.wan0_vlan_id))

        ret = self.configureSubInterfaceVLANId(json_data, interface_name="wan0", vlan_ip=self.vlan_ip,
                                               vlan_id=self.wan0_vlan_id, next_hop=self.wanem1_vlan_ip)
        assert_true("successfully" in ret)
        time.sleep(5)
        self.step.genStep("Change server key to:%s" % self.orig_key)
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.postAuthenticationByRest()
        self.verifySSHLoginWithCorrectLoginAccount()
        self.step.genInfo("Change key to test key to:%s and verify ssh login" % self.test_key)
        self.server_configuration = {
            "radius":
                [
                    {"host": self.host, "auth_port": self.auth_port, "key": self.test_key, "timeout": self.timeout,
                     "retransmit": self.retransmit}
                ],
            "tacacs": []
        }
        self.is_default_key = False
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.test_key)
        self.postAuthenticationByRest()
        self.verifySSHLoginWithCorrectLoginAccount()
        self.step.genInfo("Change key to original:%s, and verify ssh login" % self.orig_key)
        self.server_configuration = {
            "radius":
                [
                    {"host": self.host, "auth_port": self.auth_port, "key": self.orig_key, "timeout": self.timeout,
                     "retransmit": self.retransmit}
                ],
            "tacacs": []
        }
        self.is_default_key = True
        self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.postAuthenticationByRest()
        self.verifySSHLoginWithCorrectLoginAccount()

    def tear_down(self):
        self.test_server.execute("ip link del eth1.%d" % self.wan0_vlan_id)
        appliancePost(RestURL.DEPLOYMENT, self.orig_deployment_json)
        if not self.is_default_key:
            self.changeRadiusServerSecretKey(server_session=self.test_server, key=self.orig_key)
        else:
            pass
        self.changeAAASrcInterface(self.sps[0])
        self.deleteLoopbackInterface(self.sps[0], self.loopback_interface)
