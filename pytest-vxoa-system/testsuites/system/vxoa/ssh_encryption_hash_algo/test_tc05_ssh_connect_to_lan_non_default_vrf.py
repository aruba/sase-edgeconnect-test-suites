import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc05_ssh_connect_to_lan_non_default_vrf
]
class TestSshConnectToLanNonDefaultVrf(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58473: Testcase to verify ssh connectivity via lan interface with non default vrf
    author: mchavda
    """
    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.zones = ["Default"]
        self.vrfs_sp1 = ["blue"]

    def test_tc05_ssh_connect_to_lan_non_default_vrf(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1,
                                           vrfs=self.vrfs_sp1, zones=self.zones)
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface=self.dep_interfaces[4])
        time.sleep(70)
        sp_lan = {}
        sp_lan['name'] = self.sp1['name']
        sp_lan['login'] = self.sp1['login']
        sp_lan['password'] = self.sp1['password']
        sp_lan['mgmt_addr'] = self.sp1_lan0_ip
        self.sshLogInToAppliance(self.src_sess1, sp_lan)

        self.sshLogOutToAppliance(self.src_sess1)
        self.update_deployment_profile_vrf(self.sp1)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface='any')
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
