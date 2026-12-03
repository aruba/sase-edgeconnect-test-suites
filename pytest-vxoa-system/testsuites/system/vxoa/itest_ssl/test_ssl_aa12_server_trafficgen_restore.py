import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslServerTrafficgenRestore
]
class SslServerTrafficgenRestore(FlowsHelpers,TestCase):
    """
    itest,ssl/ssl_server_trafficgen_restore
    VXOA-43705:
    Connect to server-side traffic generator,
    Restore Apache configuration,check the syntax and stop the daemon,
    Remove all test directories and files we created,
    Restart the network to cleanup the interface aliases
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
        self.spa_ip = self.drive_data['auto5spa'][0]
        self.spb_ip = self.drive_data['auto5spb'][0]

    def restore_web(self):
        conf="/root/tools/bin/ssl_san_apache_conf.sh"
        hosts="/tmp/ssl_test/hosts.conf"
        self.step.genStep("Restore original Apache configuration")
        self.tgb.execute("%s restore"%(conf))
        self.step.genStep("Cleanup Apache configuration in our test directory")
        self.tgb.execute("%s clean"%(conf))
        self.step.genStep("Test Apache configuration")
        web="/usr/sbin/httpd"
        self.step.genStep("Stop Apache")
        self.tgb.execute("%s -k stop"%(web))
        self.step.genStep("Test Apache with original configuration")
        self.tgb.execute("%s -t"%(web))
        self.step.genStep("Test Apache virtual web servers configuration")
        self.tgb.execute("%s -S"%(web))

    def remove_dirs(self):
        dir="/tmp/ssl_test"
        self.tgb.execute("/bin/rm -rf %s/*"%(dir))
        self.tgb.execute("/bin/ls %s/*"%(dir))

    def restore_network(self):
        self.tgb.execute("/etc/init.d/network restart")



    def test_SslServerTrafficgenRestore(self):
        self.step.genStep("Restore Apache configuration,check the syntax and stop the daemon")
        self.restore_web()
        self.step.genStep("Remove all test directions and files we created")
        self.remove_dirs()
        self.step.genStep("Restart the network to cleanup the interface aliases")
        self.restore_network()



        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
