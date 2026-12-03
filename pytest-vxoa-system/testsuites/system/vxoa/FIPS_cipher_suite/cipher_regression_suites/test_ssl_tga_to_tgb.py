import pytest
import time

from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.FipsSsl1
]
class SslHandshake(FlowsHelpers,TestCase):
    """
    VXOA-43697:Generate certificate and private key file,copy certificate and key to each
    appliance,make sure the httpd server is stopped,run tests.
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getApplianceByIndex('ecxs'), ApMgmGlobals.getApplianceByIndex('ecmp')]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]['tgsess']  # Traffic Generator A
        self.tgb = self.tgs[1]['tgsess']  # Traffic Generator B
        self.tga_address=self.tgs[0]['mgmt_addr']
        self.tgb_address=self.tgs[1]['mgmt_addr']
        self.auto5spa_bvi0 = self.tb_para['SP1_APPIP']
        self.auto5spb_bvi0 = self.tb_para['SP2_APPIP']
        self.spa_ip = self.drive_data['auto5spa'][0]
        self.spb_ip = self.drive_data['auto5spb'][0]
        self.auto5tgb_eth1 = self.tgs[1]['datapath_ip']
        self.auto5tga_address=self.drive_data['auto5tga_address']
        self.skip_errors = True

    def dump_status(self):
        self.spsessions[0].execute("tunbug hx")
        self.spsessions[1].execute("tunbug hx")

    def test_SslHandshake(self):
        self.step.genStep("Creating tunnel between appliance")
        self.spsessions[0].execute(
            "interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spa_bvi0, self.auto5spb_bvi0))
        self.spsessions[1].execute(
            "interface tunnel t0 create %s %s 32 auto gre" % (self.auto5spb_bvi0, self.auto5spa_bvi0))
        self.spsessions[0].execute("interface tunnel t0 ipsec enable")
        self.spsessions[1].execute("interface tunnel t0 ipsec enable")
        self.spsessions[0].execute("interface tunnel t0 admin up")
        self.spsessions[1].execute("interface tunnel t0 admin up")
        self.verifyTunnelUp(tunnel='t0')
        self.step.genStep("Start ssl server")
        self.tgb.execute("openssl s_server -cert /etc/httpd/cert.pem -key /etc/httpd/key.pem -accept 443", timeout=5)
        self.step.genStep("Start ssl client")
        output = self.tga.execute("nohup openssl s_client -connect %s:443 -msg -CAfile /etc/httpd/cert.pem > nohup.out &" % self.auto5tgb_eth1, timeout=5)
        output = self.tga.execute("cat nohup.out")
        self.step.genStep("verify ssl connection")
        assert_true("CONNECTED" in output)

    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            self.tga.execute("killall -9 openssl")
            self.tgb.execute("killall -9 openssl")
            self.tga.execute("rm -f nohup.out")
            deleteTunnel(self.spsessions)
            #closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
