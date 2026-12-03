import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc11_ssh_connect_to_wan_sub_intf,
    pytest.mark.skip()
]
class TestSshDefalutAlogsWanSubIntf(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58479: Testcase to verify ssh connectivity with wan sub interface default algo
    author: mchavda
    Note: This testcase is disabled, wan sub interface is not directly pingable.
    """
    def init(self):
        self.interfaces_sp1 = [self.dep_interfaces[0]]
        self.wanem_vlan_ip = self.vlan_inf[1]
        self.sp_vlan_ip = self.vlan_inf[0]
        self.vlan_100 = "100"
        self.update_dep_lan0_100 = [
            {
                "vrf": "Default",
                "zone": "Default",
                "label": "NoLabel",
                "ip": self.sp_vlan_ip,  # ECVA wan0.100 sub ifcae ip - <redacted-ip>
                "vlan": self.vlan_100
            }]
        self.wanem_sess = createWanemCliSession(0)

    def test_tc11_ssh_defalut_algos_wan_sub_intf(self):
        self.add_sub_interface(self.sp1, self.dep_interfaces[0], self.sp_vlan_ip, vlan=self.vlan_100,
                               wanNexthop=self.wanem_vlan_ip, update_dep=self.update_dep_lan0_100[0])
        self.configureVlanOnWanem(self.wanem_sess, self.vlan_100, self.wanem_vlan_ip, self.sp_vlan_ip)
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface=self.dep_interfaces[0] + '.' +self.vlan_100)
        time.sleep(120)
        sp_wan_sub_int = {}
        sp_wan_sub_int['name'] = self.sp1['name']
        sp_wan_sub_int['login'] = self.sp1['login']
        sp_wan_sub_int['password'] = self.sp1['password']
        sp_wan_sub_int['mgmt_addr'] = self.sp_vlan_ip
        self.sshLogInToAppliance(self.wanem_sess, sp_wan_sub_int)

        self.sshLogOutToAppliance(self.wanem_sess)
        self.wanem_sess = createWanemCliSession(0)
        self.del_sub_interface(self.sp1, self.dep_interfaces[0], self.sp_vlan_ip, vlan=self.vlan_100)
        self.removeVlanOnWanem(self.wanem_sess, self.vlan_100, self.wanem_vlan_ip, self.sp_vlan_ip)
        self.updateMGMTServices(self.sp1['name'])
        closeWanemCliSession(self.wanem_sess)
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
