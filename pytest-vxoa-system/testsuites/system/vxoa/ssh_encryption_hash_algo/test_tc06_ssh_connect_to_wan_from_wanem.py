import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc06_ssh_connect_to_wan_from_wanem
]
class TestSshConnectToWanFromWanem(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58474: Testcase to verify ssh connectivity via wan interface from wanem
    author: mchavda
    """
    def test_tc06_ssh_connect_to_wan_from_wanem(self):
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface=self.dep_interfaces[0])
        time.sleep(70)
        self.wanem_sess = createWanemCliSession(0)
        sp_wan = {}
        sp_wan['name'] = self.sp1['name']
        sp_wan['login'] = self.sp1['login']
        sp_wan['password'] = self.sp1['password']
        sp_wan['mgmt_addr'] = self.sp1_wan0_ip
        self.sshLogInToAppliance(self.wanem_sess, sp_wan)

        self.sshLogOutToAppliance(self.wanem_sess)
        closeWanemCliSession(self.wanem_sess)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface='any')
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
