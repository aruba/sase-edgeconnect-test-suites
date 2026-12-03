import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.FIPS_cyphersuite_ssh_9_fips2
]
class TestSshHmacNonDefaultAlogs(FIPSSystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58476: Testcase to verify ssh connectivity with non default hmac algo
    author: mchavda
    """
    def test_tc04_ssh_hmac_non_defalut_algos(self):

        self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[0]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[1]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[2]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[3]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

        self.sshServerMacsConfig(self.src_sess1, [self.non_default_macs[4]])
        self.sshLogInToAppliance(self.src_sess1, self.sp1)
        self.sshLogOutToAppliance(self.src_sess1)

    def after(self):
        self.sshServerMacsConfig(self.src_sess1, self.default_macs)
