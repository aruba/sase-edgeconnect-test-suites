import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_ssh_fips2
]
class TestSshConnectToMgmt0FromVm(FIPSSystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58472: Testcase to verify ssh connectivity via mgmt0 interface from VM
    author: mchavda
    """
    def test_tc01_ssh_connect_to_mgmt0_from_tg(self):
        self.sshLogInToAppliance(self.src_sess1, self.sp1)

    def after(self):
        self.sshLogOutToAppliance(self.src_sess1)
