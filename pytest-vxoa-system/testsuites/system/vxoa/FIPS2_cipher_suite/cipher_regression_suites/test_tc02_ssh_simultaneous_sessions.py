import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_ssh_fips2
]
class TestSsh3SimultaneousSessions(FIPSSystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58480: Testcase to verify 3 ssh simultaneous sessions
    author: mchavda
    """
    def test_tc02_ssh_simultaneous_sessions(self):
        self.wanem_sess = createWanemCliSession(0)
        self.step.genInfo("SSH session trying from TG")
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.step.genInfo("SSH session trying from WANEM")
        self.sshLogInToAppliance(self.wanem_sess, self.sp1)

    def after(self):
        self.sshLogOutToAppliance(self.src_sess1)
        self.sshLogOutToAppliance(self.wanem_sess)
        closeWanemCliSession(self.wanem_sess)




