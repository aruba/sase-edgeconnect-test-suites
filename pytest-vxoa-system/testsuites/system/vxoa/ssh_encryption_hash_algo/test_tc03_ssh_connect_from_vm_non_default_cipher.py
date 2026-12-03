import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc03_ssh_connect_from_vm_non_default_cipher
]
class TestSshConnectFromVmNonDefaultCipher(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58471: Testcase to verify ssh connectivity from VM with non default cipher
    author: mchavda
    """
    def test_tc03_ssh_connect_from_vm_non_default_cipher(self):
        self.non_default_cipher = self.cipher_cbc
        if self.vxoa_beyond9420:
            self.non_default_cipher = self.cipher_ctr
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.sshLogInToAppliance(self.src_sess1, self.sp1, cipher=self.non_default_cipher[0], cipher_error=True)
        self.sshLogInToAppliance(self.src_sess1, self.sp1, cipher=self.default_ciphers[2], hash_alog=self.non_default_macs[0],
                                 mac_error=True)
        self.sshLogInToAppliance(self.src_sess1, self.sp1, cipher=self.non_default_cipher[1], hash_alog=self.default_macs[0],
                                 cipher_error=True)
