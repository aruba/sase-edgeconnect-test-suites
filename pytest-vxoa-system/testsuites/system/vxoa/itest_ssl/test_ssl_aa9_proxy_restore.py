import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslProxyRestore
]
class SslProxyRestore(FlowsHelpers,TestCase):
    """
    itest,ssl/ssl_proxy_restore,auto5
    VXOA-43701:
    Cleanup SSL proxy settings on the Branch appliance,
    Cleanup SSL proxy settings on the HQ appliance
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
        self.wanem=createWanemCliSession()

    def test_SslProxyRestore(self):
        self.step.genStep("Restore SSl proxy settings")
        self.step.genStep("Cleanup SSl proxy settings on the Branch appliance")
        self.spsessions[0].execute("ssl host-certificate delete all")
        self.spsessions[1].execute("ssl host-certificate delete all")
        time.sleep(1)



    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
