import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslApplianceRestore
]
class SslApplianceRestore(FlowsHelpers,TestCase):
    """
    itest,ssl/ssl_appliance_restore
    VXOA-43692:
    Clean up the appliances configuration created for the SSl proxy testing,
    Add cleanup for "out-of-ordinary" things that are not taken care of by by the next call to sp_cleanup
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

    def test_SslApplianceRestore(self):
        self.step.genStep("Clean up the appliances configuration created for the SSL proxy testing")
        self.step.genStep("Add cleanup for out-of-ordinary things that are not taken care of by the next call to sp_cleanup")
        self.spsessions[0].execute("no route-map map1 10")
        self.spsessions[0].execute("no access-list a1")
        self.spsessions[0].execute("no interface tunnel t1")
        output=self.spsessions[0].execute("show interface tunnel t1")
        assert_true('Unknown Tunnel t1' in output)

        self.spsessions[1].execute("no route-map map1 10")
        self.spsessions[1].execute("no access-list a1")
        self.spsessions[1].execute("no interface tunnel t1")
        output2=self.spsessions[1].execute("show interface tunnel t1")
        assert_true('Unknown Tunnel t1' in output2)
        time.sleep(1)



    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
