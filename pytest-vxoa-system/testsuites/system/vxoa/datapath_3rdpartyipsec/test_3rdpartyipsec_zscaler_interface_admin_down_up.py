import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_interface_admin_down_up
]
class Test3rdPartyIpsecZscalerInterfaceAdminDownUp(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42527: Go to Interface page and admin down wan0; verify all tunnels goes down.
    VXOA-42528: Go to Interface page and admin UP wan0; verify all tunnels comes up & browsing works.

    author: yizhang
    """
    def init(self):
        self.ike_identifier = [self.public_ip[0], self.public_ip[0]]  # <redacted-ip>
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def adminDownInterface(self, down=True):
        opr = 'down' if down else 'up'
        self.step.genStep("Admin %s interface wan0." % opr)
        if down:
            self.spsessions[0].execute("interface wan0 shutdown")
        else:
            self.spsessions[0].execute("no interface wan0 shutdown")
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def sendFlows(self):
        self.step.genStep("Send udp traffic: nslookup www.yahoo.com 8.8.8.8.")
        self.tg['tgsess'].execute(("nohup nslookup www.yahoo.com " + lab_credentials.get('ip_0385') + " > nslookup_output.txt &"))
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def abortFlows(self):
        self.step.genStep("Stop the traffic.")
        self.tg['tgsess'].execute("killall -9 nslookup")
        self.spsessions[0].execute("active-flows reset-all")

    def verifyFlow(self, reachable=True):
        self.step.genStep("Verify the output of nslookup.")
        output = self.tg['tgsess'].execute("cat nslookup_output.txt")
        self.step.genInfo("Output of nslookup: %s." % output)
        assert_equal(bool(re.findall(r"Name:.*yahoo.com.*\s*Address:.*[\d.]*", output)), reachable)

    def verifyTunnelDown(self):
        self.step.genStep("Verify tunnels are down.")
        for pt_tunnel in self.pt_tunnel:
            assert_false(self.tun_cli.verifyTunnelUp(self.spsessions[0], pt_tunnel, loops=1))

    def test_3rdpartyipsec_zscaler_interface_admin_down_up(self):
        self.createPtTunnel()
        self.verifyTunnelUp()
        time.sleep(10)
        self.sendFlows()
        self.abortFlows()
        self.verifyFlow(True)

        self.adminDownInterface(down=True)
        self.verifyTunnelDown()
        self.sendFlows()
        self.abortFlows()
        self.verifyFlow(reachable=False)

        self.adminDownInterface(down=False)
        self.verifyTunnelUp()
        time.sleep(10)
        self.sendFlows()
        self.abortFlows()
        self.verifyFlow(reachable=True)

    def restore(self):
        self.adminDownInterface(down=False)
