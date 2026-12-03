import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc08_ssh_hmac_non_defalut_algos,
    pytest.mark.skip(reason='[VXOA-79570] Work as designed non default configs always overwritten by default configs from orchestrator, default ssh configs we have separate cases already')
]
class TestSshHmacNonDefaultAlogs(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58476: Testcase to verify ssh connectivity with non default hmac algo
    author: mchavda
    """
    def test_tc08_ssh_hmac_non_defalut_algos(self):
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)  # hmac-sha1 (default)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)

        self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[0]])  # hmac-sha1-96(non-default)
        time.sleep(5)
        self.sshLogInToAppliance(self.src_sess1, self.sp1, hash_alog=self.non_default_macs[0])
        self.verifySshServerMacs(self.src_sess1, macs=[self.non_default_macs[0]])

        # Removed support of below hmac-algos from 9.1.x

        # self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[1]])
        # self.sshLogInToAppliance(self.src_sess1, self.sp1)
        # self.verifySshServerMacs(self.src_sess1, macs=[self.non_default_macs[1]])
        #
        # self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[2]])
        # self.sshLogInToAppliance(self.src_sess1, self.sp1)
        # self.verifySshServerMacs(self.src_sess1, macs=[self.non_default_macs[2]])
        #
        # self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[3]])
        # self.sshLogInToAppliance(self.src_sess1, self.sp1)
        # self.verifySshServerMacs(self.src_sess1, macs=[self.non_default_macs[3]])
        #
        # self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[4]])
        # self.sshLogInToAppliance(self.src_sess1, self.sp1)
        # self.verifySshServerMacs(self.src_sess1, macs=[self.non_default_macs[4]])

        self.sshServerMacsConfig(self.src_sess1, self.default_macs)
        time.sleep(5)
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
