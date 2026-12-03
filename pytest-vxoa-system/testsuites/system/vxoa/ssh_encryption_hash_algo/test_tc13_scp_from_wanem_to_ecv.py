import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ssh_encrypt_hash_algo_temp import *

pytestmark = [
    pytest.mark.system_test_ssh_encrypt,
    pytest.mark.system_test_ssh_encrypt_vrf,
    pytest.mark.test_tc13_scp_from_wanem_to_ecv
]
class TestScpFromWanemToEcv(SystemVxoaSshEncryptHashAlgoTemp, TestCase):
    """
    VXOA-58481: Testcase to verify scp from wanem to ECV
    author: mchavda
    """
    def init(self):
        self.wanem_sess = createWanemCliSession(0)
        self.sp1_sess = self.allspsessions[0]
        self.filename = "temp.txt"

    def test_tc13_scp_from_wanem_to_ecv(self):
        self.verifySshServerConfig(self.sp1_sess, ciphers=self.default_ciphers)
        self.verifySshServerMacs(self.sp1_sess, macs=self.default_macs)
        self.step.genStep("Create %s file" % self.filename)
        self.wanem_sess.execute('touch %s' % self.filename)
        self.step.genStep("SCP temp.txt file from Wanem to ECV")
        #res = self.wanem_sess.execute('sshpass -p "<redacted>" scp -o StrictHostKeyChecking=no temp.txt admin@<redacted-ip>:~/')
        cmd = "sshpass -p {0} scp -o StrictHostKeyChecking=no temp.txt {1}@{2}:~/".format(
            self.sp1['password'], self.sp1['login'], self.sp1['mgmt_addr'])
        self.wanem_sess.execute(cmd)
        # special switch from cli to appliance shell
        applianceCliToShell(self.sp1_sess)
        self.step.genStep("List %s file" % self.filename)
        res = self.sp1_sess.execute('ls -l %s' % self.filename)
        self.step.genInfo(res)
        assert_true(self.filename in res)

    def after(self):
        self.step.genStep("Remove %s file" % self.filename)
        self.sp1_sess.execute('rm -f %s' % self.filename)
        self.wanem_sess.execute('rm -f %s' % self.filename)
        # special switch from shell to appliance cli
        applianceShellToCli(self.sp1_sess)
        closeWanemCliSession(self.wanem_sess)
