import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_ssh_9_fips2
]
class TestSshNonDefaultCipher(FIPSSystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58475: Testcase to verify ssh connectivity with non default cipher
    author: mchavda
    """

    def test_tc03_ssh_non_default_cipher(self):
        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[0]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[1]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[2]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[3]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[4]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[5]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

    def after(self):
        self.sshServerConfig(self.src_sess1, ciphers=self.cipher_ctr)
