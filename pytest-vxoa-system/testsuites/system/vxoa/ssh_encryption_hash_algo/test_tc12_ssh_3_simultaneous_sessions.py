import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc12_ssh_3_simultaneous_sessions
]
class TestSsh3SimultaneousSessions(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58480: Testcase to verify 3 ssh simultaneous sessions
    author: mchavda
    """
    def test_tc12_ssh_3_simultaneous_sessions(self):
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.wanem_sess = createWanemCliSession(0)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogInToAppliance(self.wanem_sess, self.sp1)
        self.sshLogInToAppliance(self.gms_session, self.sp1)

        self.sshLogOutToAppliance(self.src_sess1)
        self.sshLogOutToAppliance(self.wanem_sess)
        self.sshLogOutToAppliance(self.gms_session)
        closeWanemCliSession(self.wanem_sess)
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
