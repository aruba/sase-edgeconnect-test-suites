import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_aaa,
    pytest.mark.administration_user_management,
    pytest.mark.test_verify_cfd_te_794_aaa_mgmt_src_intf_loopback_login_to_sp_with_tacacs_server_authentication_on_wan_sub_interface
]
class TestVerifyCfdTe794AaaMgmtSrcIntfloopbackLoginToSpWithTacacsServerAuthenticationOnwanSubInterface(SystemVxoaUserAuthAAATemp, TestCase):
    """
    VXOA-60419: CFD TE-794, Config loopback interface for RADIUS/TACACS+ on management services as source interface and
    verify TACACS+ authentication when Servers are reachable on WAN sub interfaces
    features: tacacs+, aaa authentication, loopback, management services
    author: npadala
    """

    def init(self):
        self.server_auth_types = ['tacacs']
        self.authentication_order = ['tacacs+', None, 'local']
        self.vlan_ip = (lab_credentials.get('ip_2077'))
        self.wan0_vlan_id = 30
        self.wanem1_vlan_ip = (lab_credentials.get('ip_2076'))
        self.test_server = self.wanemsession
        self.host = self.wanem1_vlan_ip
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
        self.loopback_interface = self.drive_data['loopback_interface'][0]
        self.loopback_ip = self.drive_data['loopback_ip'][1]

    def test_verify_cfd_te_794_aaa_mgmt_src_intf_loopback_login_to_sp_with_tacacs_server_authentication_on_wan_sub_interface(self):
        self.createLoopbackInterface(self.sps[0], self.loopback_interface, self.loopback_ip)
        self.changeAAASrcInterface(self.sps[0], self.loopback_interface)
        self.systemVxoaUserAuthAAATemp()
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deployment_json = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))
        self.test_server.execute(
            "ip link add link eth1 name eth1.%d type vlan id %d" % (self.wan0_vlan_id, self.wan0_vlan_id))
        self.test_server.execute(
            ("ifconfig eth1.%d %s netmask 255.255.255.0") % (self.wan0_vlan_id, self.wanem1_vlan_ip))
        self.test_server.execute(
            "ip route add %s via %s dev eth1.%d" % ('.'.join(self.loopback_ip.split('.')[:-1]) + '.0/24', self.vlan_ip, self.wan0_vlan_id))

        ret = self.configureSubInterfaceVLANId(json_data, interface_name="wan0", vlan_ip=self.vlan_ip,
                                               vlan_id=self.wan0_vlan_id, next_hop=self.wanem1_vlan_ip)
        assert_true("successfully" in ret)
        self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.orig_key)
        self.postAuthenticationByRest()
        self.verifySSHLoginWithCorrectLoginAccount()
        self.step.genInfo("Change key to test key and verify ssh login")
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
        self.verifySSHLoginWithCorrectLoginAccount()
        self.step.genInfo("Change key to original key and verify ssh login")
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
        self.verifySSHLoginWithCorrectLoginAccount()

    def tear_down(self):
        self.test_server.execute("ip link del eth1.%d" % self.wan0_vlan_id)
        appliancePost(RestURL.DEPLOYMENT, self.orig_deployment_json)
        if not self.is_default_key:
            self.changeTacacsServerSecretKey(server_session=self.test_server, key=self.orig_key)
        else:
            pass
        self.changeAAASrcInterface(self.sps[0])
        self.deleteLoopbackInterface(self.sps[0], self.loopback_interface)
