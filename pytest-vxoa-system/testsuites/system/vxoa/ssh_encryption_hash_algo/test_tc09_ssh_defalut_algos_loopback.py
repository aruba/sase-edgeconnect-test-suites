import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc09_ssh_defalut_algos_loopback
]
class TestSshDefalutAlogsLoopback(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58477: Testcase to verify ssh connectivity with loopback interface
    author: mchavda
    """
    def test_tc09_ssh_defalut_algos_loopback(self):
        self.addloopback(self.sp1, inf=self.loopbackint, ipaddr=self.loopbackip, mask=self.loopbackmask, zone=0)
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface=self.loopbackint)
        time.sleep(70)
        sp_loopback = {}
        sp_loopback['name'] = self.sp1['name']
        sp_loopback['login'] = self.sp1['login']
        sp_loopback['password'] = self.sp1['password']
        sp_loopback['mgmt_addr'] = self.loopbackip
        self.sshLogInToAppliance(self.src_sess1, sp_loopback)

        self.sshLogOutToAppliance(self.src_sess1)
        self.deleteLoopback(self.sp1)
        self.updateMGMTServices(self.sp1['name'])
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
