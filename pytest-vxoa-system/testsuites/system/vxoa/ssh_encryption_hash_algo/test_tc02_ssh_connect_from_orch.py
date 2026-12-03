import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc02_ssh_connect_from_orch
]
class TestSshConnectFromOrch(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58470: Testcase to verify ssh connectivity from orchestrator
    author: mchavda
    """
    def test_tc02_ssh_connect_from_orch(self):
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.sshLogInToAppliance(self.gms_session, self.sp1)

    def after(self):
        self.sshLogOutToAppliance(self.gms_session)