import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestVerifyApplianceSameStaticIpForWan0WithoutReboot
]
class TestVerifyApplianceSameStaticIpForWan0WithoutReboot(FlowsHelpers, DhcpHelpers, TestCase):
    """
    vxoa-3208:Verify appliance could use the same static IP for wan0 without reboot.
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession()

    def test_VerifyApplianceSameStaticIpForWan0WithoutReboot(self):
        self.step.genStep("Enable DHCP for wan0 using CLI.")
        response = self.wanemsession.execute("service dhcpd status")
        self.step.genInfo(response)
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')

        self.step.genStep("Verify wan0 is able to receive IP from DHCP server.")
        time.sleep(20)
        response = self.spsessions[0].execute("show interfaces wan0")
        ip = re.findall("IPv4 address.*?([0-9.]+)", response)[0]
        self.step.genInfo("Get dhcp assigned ip address: " + ip)

        self.step.genStep("Assign same static IP on wan0 using CLI.")
        #Assign static ip address with generated ip from dhcp server
        self.assignStaticIpForInterface(self.spsessions[0], self.sps[0], ip, "wan0")

        self.step.genStep("Verify overlay/underlay tunnel remain up. Verify appliance shouldn't require to be rebooted.")
        time.sleep(10)
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        #check if it needs to reboot
        response = self.spsessions[0].execute("show system")
        resultText = re.findall("REBOOT REQUIRED", response)
        assert_false(resultText, "It shouldn't require to be rebooted. Test case is failed here!")

    def tearDown(self):
        try:
            self.step.genStep("Restore default static IP for wan0.")
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
            closeWanemCliSession(self.wanemsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
