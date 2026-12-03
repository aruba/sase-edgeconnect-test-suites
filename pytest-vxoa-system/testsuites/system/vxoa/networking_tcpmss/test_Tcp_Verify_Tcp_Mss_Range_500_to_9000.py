import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.TestTcpVerifyTcpMssRange500To9000
]
class TestTcpVerifyTcpMssRange500To9000(FlowsHelpers, TestCase):
    """
    VXOA-32022:Verify TCP MSS range is 500 to 9000, test with 499 and 9001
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
        self.set_mss1 = "499"
        self.set_mss2 = "9001"
        self.set_default="9000"

    def test_TestTcpVerifyTcpMssRange500To9000(self):
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        output1=self.spsessions[0].execute("system max-tcp-mss %s" % self.set_mss1)
        output2=self.spsessions[0].execute("system max-tcp-mss %s" % self.set_mss2)
        flag='Value must be between 500 and 9000'
        assert_true(flag in output1)
        assert_true(flag in output2)
        self.spsessions[1].execute("system max-tcp-mss %s" % self.set_mss1)
        output3 = self.spsessions[1].execute("system max-tcp-mss %s" % self.set_mss1)
        output4 = self.spsessions[1].execute("system max-tcp-mss %s" % self.set_mss2)
        assert_true(flag in output3)
        assert_true(flag in output4)




    def tearDown(self):
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        try:
            self.step.genStep("Restore changes.")
            self.spsessions[0].execute("system max-tcp-mss %s" % self.set_default)
            self.spsessions[1].execute("system max-tcp-mss %s" % self.set_default)
            #abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
