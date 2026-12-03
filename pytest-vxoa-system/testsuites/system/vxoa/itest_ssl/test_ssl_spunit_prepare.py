import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslSpunitPrepare
]
class SslSpunitPrepare(FlowsHelpers,TestCase):
    """
    VXOA-43706:Configure appliance with the SSL SPUNIT test files,
    Verify if the files are copied fine
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]['tgsess']  # Traffic Generator A
        self.tgb = self.tgs[1]['tgsess']  # Traffic Generator B
        self.tga_address = self.tgs[0]['mgmt_addr']
        self.tgb_address = self.tgs[1]['mgmt_addr']
        self.auto5spa_bvi0 = self.tb_para['SP1_APPIP']
        self.auto5spb_bvi0 = self.tb_para['SP2_APPIP']
        self.wanem = createWanemCliSession()
        self.wanem1_ip = self.drive_data['auto5wanem1_eth1'][0]
        self.spa_ip = self.drive_data['auto5spa'][0]
        self.spb_ip = self.drive_data['auto5spb'][0]
        self.auto5tga_address=self.drive_data['auto5tga_address'][0]
        self.spsession_cli_shell_0 = ApplianceSession(self.sps[0])
        self.spsession_cli_shell_1 = ApplianceSession(self.sps[1])


    def test_SslSpunitPrepare(self):
        self.step.genStep("Configure appliance with the SSL SPUNIT test files")
        applianceCliToShell(self.spsession_cli_shell_0)
        self.spsession_cli_shell_0.execute("rm -rf /tmp/ssl_test")
        self.spsession_cli_shell_0.execute("scp root@%s:/tools/files/sslpd/ssl_test/ /tmp"%(self.auto5tga_address))
        self.spsession_cli_shell_0.execute(lab_credentials.get('root_password'))
        self.step.genStep("Verify if the files are copied fine")
        self.spsession_cli_shell_0.execute("ls /tmp/ssl_test/files.md5")
        self.spsession_cli_shell_0.execute("cd /tmp/ssl_test")
        self.spsession_cli_shell_0.execute("/usr/bin/md5sum -c files.md5")
        applianceShellToCli(self.spsession_cli_shell_0)
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
