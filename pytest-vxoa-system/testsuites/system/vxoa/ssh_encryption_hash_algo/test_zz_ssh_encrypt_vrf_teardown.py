import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.system_test_ssh_encrypt_teardown
]
class TestVrfSshEncryptionTeardown(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    Clear configurations done for SSH encryption feature
    author: mchavda
    """
    def test_zz_ssh_encryption_teardown(self):
        self.delete_segments()
        self.disable_vrf()
