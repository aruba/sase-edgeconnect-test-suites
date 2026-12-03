import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc10_ssh_connect_to_lan_sub_intf,
    pytest.mark.skip()
]
class TestSshDefalutAlogsLanSubIntf(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58478: Testcase to verify ssh connectivity with lan sub interface default algo
    author: mchavda
    Note: This testcase is disabled, lan sub interface is not directly pingable.
    """
    def init(self):
        self.interfaces_sp1 = [self.dep_interfaces[2]]
        self.tga_vlan = self.vlan_inf[1]
        self.lan_vlan = self.vlan_inf[0]
        self.vlan_100 = "100"
        self.update_dep_lan0_100 = [
            {
                "vrf": "Default",
                "zone": "Default",
                "label": "NoLabel",
                "ip": self.lan_vlan,  # ECVA lan0.100 sub ifcae ip - <redacted-ip>
                "vlan": self.vlan_100
            }]

    def test_tc10_ssh_defalut_algos_lan_sub_intf(self):
        self.add_sub_interface(self.sp1, self.dep_interfaces[4], self.lan_vlan, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan0_100[0])
        self.configureVlanOnTg(self.src_sess1, self.vlan_100, self.tga_vlan, self.lan_vlan)
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface=self.dep_interfaces[4] + '.' +self.vlan_100)
        time.sleep(120)
        sp_lan_sub_int = {}
        sp_lan_sub_int['name'] = self.sp1['name']
        sp_lan_sub_int['login'] = self.sp1['login']
        sp_lan_sub_int['password'] = self.sp1['password']
        sp_lan_sub_int['mgmt_addr'] = self.lan_vlan
        self.sshLogInToAppliance(self.src_sess1, sp_lan_sub_int)

        self.sshLogOutToAppliance(self.src_sess1)
        self.src_sess1 = createSpecificTgInfos(self.tgs_name, 'full')[0]['tgsess']
        self.del_sub_interface(self.sp1, self.dep_interfaces[4], self.lan_vlan, vlan=self.vlan_100)
        self.removeVlanOnTg(self.src_sess1, self.vlan_100, self.lan_vlan)
        self.updateMGMTServices(self.sp1['name'])
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
