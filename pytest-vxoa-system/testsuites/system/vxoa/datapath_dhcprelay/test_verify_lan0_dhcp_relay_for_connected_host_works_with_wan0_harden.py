import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcprelay,
    pytest.mark.TestVerifyLan0DhcpRelayForConnectedHostWorksWithWan0Harden,
    pytest.mark.skip()
]
class TestVerifyLan0DhcpRelayForConnectedHostWorksWithWan0Harden(DhcpHelpers, TestCase):
    """
    vxoa-3538:Verify lan0 dhcp relay for connected host works with wan0 hardened
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.defaultRoute = self.getDefaultRoute(self.tgs[1]["tgsess"])

    def test_VerifyLan0DhcpRelayForConnectedHostWorksWithWan0Harden(self):
        self.step.genStep("Remove the tunnel and create ipsec tunnel")
        deleteTunnel(self.spsessions)
        resetTunnel(self.spsessions, self.sps)

        self.step.genStep("Modify wan0 of spb to harden.")
        self.spsessions[1].execute("system router rtr3 ip %s harden" % self.tb_para["SP2_APPIP"])

        self.step.genStep("In tgb, run interface restart commands. And you will lost connection to tgb.")
        self.tgs[1]["tgsess"].execute("ifdown eth1")
        self.tgs[1]["tgsess"].execute_async('ifup eth1')
        res = None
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
            self.restoreInterfaces(self.spsessions, self.sps)
            self.spsessions[1].execute("no ip default-gateway")
            self.spsessions[1].execute("ip default-gateway %s wan0" % self.tb_para["WANEM_DPIP2"])
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)