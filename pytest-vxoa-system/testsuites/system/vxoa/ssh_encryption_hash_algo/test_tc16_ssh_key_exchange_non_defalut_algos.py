import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc16_ssh_key_exchange_non_defalut_algos,
    pytest.mark.skip(reason='[VXOA-79570] Work as designed non default configs always overwritten by default configs from orchestrator, default ssh configs we have separate cases already')
]
class TestSshKeyExchangeNonDefaultAlogs(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-: Testcase to verify ssh connectivity with non default key exchange algo
    Category/group: ssh_encrypt, code_coverage
    Feature: ssh encryption
    Supported version: 9.1.1.x
    """
    def test_tc16_ssh_key_exchange_non_defalut_algos(self):
        if self.beyond911:
            self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
            self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)  # diffie-hellman-group14-sha1 (default)
            self.verifySshServerKex(self.allspsessions[0], kexs=self.default_kex)
            self.sshLogInToAppliance(self.src_sess1, self.sp1)

            self.sshServerKexConfig(self.src_sess1, [self.default_kex[0], self.non_default_kexs[2]])  # diffie-hellman-group14-sha256(non-default)
            time.sleep(5)
            self.sshLogInToAppliance(self.src_sess1, self.sp1)
            self.verifySshServerKex(self.src_sess1, kexs=[self.default_kex[0], self.non_default_kexs[2]])
        else:
            self.step.genInfo("Key exchange configurtaion supported in 9.1.1.x")

        if self.beyond911:
            self.sshServerKexConfig(self.src_sess1, self.default_kex)
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
