import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc07_ssh_non_default_cipher,
    pytest.mark.skip(reason='[VXOA-79570] Work as designed non default configs always overwritten by default configs from orchestrator, default ssh configs we have separate cases already')
]
class TestSshNonDefaultCipher(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58475: Testcase to verify ssh connectivity with non default cipher
    author: mchavda
    """
    def test_tc07_ssh_non_default_cipher(self):
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)

        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[0]])
        time.sleep(5)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.verifySshServerConfig(self.src_sess1, [self.non_default_ciphers[0]])

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[1]])
        time.sleep(5)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.verifySshServerConfig(self.src_sess1, [self.non_default_ciphers[1]])

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[2]])
        time.sleep(5)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.verifySshServerConfig(self.src_sess1, [self.non_default_ciphers[2]])

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[3]])
        time.sleep(5)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.verifySshServerConfig(self.src_sess1, [self.non_default_ciphers[3]])

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[4]])
        time.sleep(5)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.verifySshServerConfig(self.src_sess1, [self.non_default_ciphers[4]])

        self.sshServerConfig(self.src_sess1, ciphers=[self.non_default_ciphers[5]])
        time.sleep(5)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.verifySshServerConfig(self.src_sess1, [self.non_default_ciphers[5]])

        self.sshServerConfig(self.src_sess1, ciphers=self.default_ciphers)
        time.sleep(5)
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
