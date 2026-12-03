import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestVerifyApplianceDifferentStaticIpForWan0WithoutReboot
]
class TestVerifyApplianceDifferentStaticIpForWan0WithoutReboot(FlowsHelpers, DhcpHelpers, TestCase):
    """
    vxoa-3209 : Verify appliance could use a different static IP for wan0 without reboot.
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def test_VerifyApplianceDifferentStaticIpForWan0WithoutReboot(self):
        self.step.genStep("Assign different static IP on wan0 using CLI.")
        differentIp = self.__generateDifferentIp()
        self.assignStaticIpForInterface(self.spsessions[0], self.sps[0], differentIp, "wan0")

        self.step.genInfo("Verify overlay will rebuild the tunnel with new IP. Verify appliance shouldn't require to be rebooted.")
        time.sleep(10)
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.verifyIpInTunnels(self.spsessions[0], differentIp)
        self.__verifyNoNeedReboot()

        self.step.genStep("Enable DHCP for wan0 using CLI.")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')

        self.step.genInfo("Verify wan0 is able to receive new IP from DHCP server.")
        self.step.genInfo("Verify this new IP reflects in output of command in step #3.")
        time.sleep(10)
        ip = self.__waitUntilDhcpIpAddressFetched()

        self.step.genInfo("Get dhcp assigned ip address: " + ip)

        self.step.genInfo("Verify overlay will rebuild the tunnel with this new IP.")
        self.step.genInfo("Verify appliance shouldn't require to be rebooted.")
        time.sleep(10)
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.__waitUntilTextDisplayed("show tunnel", ip)
        self.__verifyNoNeedReboot()

        self.step.genStep("Restore default static IP for wan0.")

    def __generateDifferentIp(self):
        response = self.spsessions[0].execute("show interfaces wan0")
        ip = re.findall("IPv4 address.*?([0-9.]+)", response)[0]
        lastField = 0
        if int(re.split(r'\.',ip)[3]) < 254:
            lastField = int(re.split(r'\.',ip)[3]) + 1
        else:
            lastField = int(re.split(r'\.',ip)[3]) - 1
        return '.'.join(re.split(r'\.',ip)[0:3]) + "." + str(lastField)

    def __verifyNoNeedReboot(self):
        #check if it needs to reboot
        response = self.spsessions[0].execute("show system")
        resultText = re.findall("REBOOT REQUIRED", response)
        assert_false(resultText, "It shouldn't require to be rebooted. Test case is failed here!")

    def __waitUntilDhcpIpAddressFetched(self, timeout=30):
        while timeout > 0:
            response = self.spsessions[0].execute("show interfaces wan0")
            ip = re.findall("IPv4 address.*?([0-9.]+)", response)
            if ip is not None and len(ip) > 0:
                return ip[0]
            else:
                timeout = timeout - 1
                time.sleep(1)
        assert_true(0, "Timeout %d no ip address fetched."% timeout)

    def __waitUntilTextDisplayed(self, command, expectedText, timeout=50):
        while timeout > 0:
            response = self.spsessions[0].execute(command)
            result = re.findall(expectedText, response)
            if result is not None and len(result) > 0:
                return result[0]
            else:
                timeout = timeout - 2
                time.sleep(2)
        assert_true(0, "Timeout %d no expected text %s."% (timeout, expectedText))

    def tearDown(self):
        try:
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
