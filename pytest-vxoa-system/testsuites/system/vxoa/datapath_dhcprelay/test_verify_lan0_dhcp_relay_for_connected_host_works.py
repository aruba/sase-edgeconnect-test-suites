import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcprelay,
    pytest.mark.TestVerifyLan0DhcpRelayForConnectedHostWorks,
    pytest.mark.skip()
]
class TestVerifyLan0DhcpRelayForConnectedHostWorks(DhcpHelpers, TestCase):
    """
    vxoa-3531:Verify lan0 dhcp relay for connected host works
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.defaultRoute = self.getDefaultRoute(self.tgs[1]["tgsess"])

    def test_VerifyLan0DhcpRelayForConnectedHostWorks(self):
        self.step.genStep("In tgb, run interface restart commands. And you will lost connection to tgb.")
        self.tgs[1]["tgsess"].execute("ifdown eth1")
        self.tgs[1]["tgsess"].execute_async('ifup eth1')
        while True:
            res = self.tgs[1]["tgsess"].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

        ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]["tgsess"])
        assert_true(ip.strip() != "")
        self.step.genInfo("Get ip address: %s" % ip)

    def tearDown(self):
        try:
            self.step.genInfo("Restore default route on tgb.")
            self.setDefaultRoute(session=self.tgs[1]["tgsess"], defaultRoute=self.defaultRoute)
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
