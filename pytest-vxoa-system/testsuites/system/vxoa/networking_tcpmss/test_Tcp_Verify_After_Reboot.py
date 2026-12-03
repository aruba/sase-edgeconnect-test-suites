import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_mini,
    pytest.mark.TestTcpVerifyAfterReboot
]
class TestTcpVerifyAfterReboot(FlowsHelpers, TestCase):
    """
    VXOA-32021:Change TCP MSS setting and reboot the box, verify after reboot
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B
        self.set_mss1 = "1500"
        self.set_mss2 = "1500"
        self.set_default="9000"

    def test_TestTcpVerifyAfterReboot(self):
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        output1=self.spsessions[0].execute("system max-tcp-mss %s" % self.set_mss1)
        self.spsessions[0].execute("write memory")
        self.spsessions[0].execute("reboot")
        assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
        time.sleep(3)
        self.spsessions[0] = ApplianceSession(ApMgmGlobals.getAppliance())
        output3=self.spsessions[0].execute("show running-config")
        re1=re.findall(r"system max-tcp-mss 1500",output3)[0]
        assert_equal(re1,"system max-tcp-mss 1500")

    def tearDown(self):
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        try:
            self.step.genStep("Restore changes.")
            self.spsessions[0].execute("system max-tcp-mss %s" % self.set_default)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
