import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc15_sftp_from_wanem_to_ecv
]
class TestSftpFromWanemToEcv(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-: Testcase to verify sftp from wanem to ECV
    author: mchavda
    """
    def init(self):
        self.wanem_sess = createWanemCliSession(0)
        self.sp1_sess = self.allspsessions[0]

    def test_tc15_sftp_from_wanem_to_ecv(self):
        self.verifySshServerConfig(self.sp1_sess, ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.sp1_sess, macs=self.default_macs)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface=self.dep_interfaces[0])
        time.sleep(70)
        cmd = "sshpass -p {0} sftp -o StrictHostKeyChecking=no {1}@{2}".format(
            self.sp1['password'], self.sp1['login'], self.sp1_wan0_ip)
        self.step.genStep("Sftp from wanem1 to appliance")
        self.wanem_sess.execute(cmd)
        self.step.genInfo("Sftp logged in successfully")


        closeWanemCliSession(self.wanem_sess)
        self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface='any')
        # Existing sp session expire when mgmtd process restart so need to create new sp sessions
        self.recreateAllSpSession()
