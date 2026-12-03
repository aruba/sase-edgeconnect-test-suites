import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcprelay,
    pytest.mark.TestVerifyLan0DhcpRelayToBridgeModeForConnectedHostWorks,
    pytest.mark.skip()
]
class TestVerifyLan0DhcpRelayToBridgeModeForConnectedHostWorks(DhcpHelpers, TestCase):
    """
    vxoa-3559:Verify lan0 dhcp relay to bridge mode for connected host works
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.defaultRoute = self.getDefaultRoute(self.tgs[1]["tgsess"])
        self.orig_mode_scripts = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system rout' in x]
        self.__ChangeFromInlineToBridgeMode()

    def __ChangeFromInlineToBridgeMode(self):
        self.step.genStep("Change to bridge mode on appliance")
        self.spsessions[0].execute("system mode bridge ip %s 255.255.255.0 nexthop %s" % (
        self.tb_para["SP1_APPIP"], self.tb_para["WANEM_DPIP1"]))
        self.spsessions[0].execute("write memory")
        response = self.spsessions[0].execute("show system")
        if "REBOOT REQUIRED" in response:
            self.__reboot()

    def __reboot(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
        self.spsessions[0].close()
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)

    def test_VerifyLan0DhcpRelayToBridgeModeForConnectedHostWorks(self):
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
            self.step.genInfo("Restore mode on spa.")
            list(map(lambda x: self.spsessions[0].execute(x), self.orig_mode_scripts))
            time.sleep(5)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            response = self.spsessions[0].execute("show system")
            if "REBOOT REQUIRED" in response:
                self.__reboot()

            self.step.genInfo("Restore default route on tgb.")
            self.setDefaultRoute(session=self.tgs[1]["tgsess"], defaultRoute=self.defaultRoute)
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
