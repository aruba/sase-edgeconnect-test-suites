import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc04_ssh_connect_to_mgmt0_from_vm
]
class TestSshConnectToMgmt0FromVm(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58472: Testcase to verify ssh connectivity via mgmt0 interface from VM
    author: mchavda
    """
    def test_tc04_ssh_connect_to_mgmt0_from_vm(self):
        self.verifySshServerConfig(self.allspsessions[0], ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.allspsessions[0], macs=self.default_macs)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface='mgmt0')
        time.sleep(70)
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface='any')
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
