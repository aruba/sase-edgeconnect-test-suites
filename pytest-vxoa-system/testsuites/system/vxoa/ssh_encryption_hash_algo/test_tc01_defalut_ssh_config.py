import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc01_defalut_ssh_config
]
class TestDefaultSshConfig(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58469: Testcase for verify default ssh config
    author: mchavda
    """
    def test_tc01_ssh_encrypt(self):
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.verifySshServerHostKey(self.allspsessions[0])
        self.verifySshClient(self.allspsessions[0])
