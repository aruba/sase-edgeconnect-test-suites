import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslClientTrafficgenRestore
]
class SslClientTrafficgenRestore(FlowsHelpers,TestCase):
    """
    itest,ssl/ssl_client_trafficgen_restore
    VXOA-43695:
    Connect to client-side traffic generator,
    Restore hosts configuration,
    Remove test directories and files
    Restore the network to clean up dynamic routes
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
        self.tga_address=self.tgs[0]['mgmt_addr']
        self.tgb_address=self.tgs[1]['mgmt_addr']
        self.auto5spa_bvi0 = self.tb_para['SP1_APPIP']
        self.auto5spb_bvi0 = self.tb_para['SP2_APPIP']
        self.wanem = createWanemCliSession()
        self.wanem1_ip = self.drive_data['auto5wanem1_eth1'][0]
        self.spa_ip = self.drive_data['auto5spa'][0]
        self.spb_ip = self.drive_data['auto5spb'][0]
        self.ntpserver=self.drive_data['ntpserver'][0]

    def restore_hosts(self):
        self.step.genStep("Restore original hosts file from the backup")
        hosts="/etc/hosts"
        hosts_bak="/tmp/ssl_test/hosts.original"
        self.tga.execute("/bin/ls %s"%(hosts_bak))
        self.tga.execute("/bin/cp -f %s %s"%(hosts_bak,hosts))

    def remove_dirs(self):
        self.step.genStep("Remove test directories and files")
        self.step.genStep("Remove existing directories")
        dir="/tmp/ssl_test"
        self.tga.execute("/bin/rm -rf %s"%(dir))
        self.tga.execute("/bin/ls -d %s"%(dir))


    def test_SslClientTrafficgenRestore(self):
        self.step.genStep("Restore hosts configuration")
        self.restore_hosts()

        self.step.genStep("Remove test directories and files")
        self.remove_dirs()

        self.step.genStep("Restore the network to clean up dynamic routes")
        self.tga.execute("/etc/init.d/network restart")
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
