import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.system_test_ssh_encrypt_setup
]
class TestVrfSshEncryptionSetup(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    Setup for vrf ssh encryption algorithms.
    author: mchavda
    """
    def test_aa_ssh_encryption_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.gmsrest.removeApplyOverlay()
