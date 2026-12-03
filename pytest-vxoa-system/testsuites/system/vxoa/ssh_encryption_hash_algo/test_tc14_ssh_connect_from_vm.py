import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc14_ssh_connect_from_vm
]
class TestSshConnectFromVm(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58482: Testcase to verify ssh connectivity from VM
    author: mchavda
    """
    def test_tc14_ssh_connect_from_vm(self):
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)

    def after(self):
        self.sshLogOutToAppliance(self.src_sess1)
