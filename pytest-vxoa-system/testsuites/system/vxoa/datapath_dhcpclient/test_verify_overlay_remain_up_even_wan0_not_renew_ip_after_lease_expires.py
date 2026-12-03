import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestVerifyOverlayRemainUpEvenWan0NotRenewIpAfterLeaseExpires
]
class TestVerifyOverlayRemainUpEvenWan0NotRenewIpAfterLeaseExpires(FlowsHelpers, DhcpHelpers, TestCase):
    """
    vxoa-3210:Verify overlay should remain up even wan0 couldn't renew the IP after lease expires.
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wanemsession = createWanemCliSession(0)
        self.fname = "/tmp/vxoa-3210.log"
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))

    def test_VerifyOverlayRemainUpEvenWan0NotRenewIpAfterLeaseExpires(self):
        self.step.genStep("Enable DHCP for wan0 using CLI.")
        self.wanemsession.execute("service dhcpd start")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')

        self.step.genStep("Verify wan0 could receive the IP via DHCP.")
        time.sleep(60)
        response = self.spsessions[0].execute("show interfaces wan0")
        ip = re.findall("IPv4 address.*?([0-9.]+)", response)[0]
        self.step.genInfo("Get dhcp assigned ip address: " + ip)
        assert_true(ip, "Expected result it should get ip address now!")

        self.step.genStep("Stop service dhcpd on dhcp server(wanem) and wait for a few minutes.")
        self.wanemsession.execute("service dhcpd stop")
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("nohup tail -f /var/log/messages|grep -i tunneld > %s &" % self.fname)
        #waiting time should bigger than dhcp_max_lease_time, assume dhcp_max_lease_time is 300, configured in getDhcpConfigurationFromIp of system_helpers.py
        time.sleep(400)
        self.spsessions[0].execute("killall -9 tail")
        log = self.spsessions[0].execute("cat %s" % self.fname)
        self.spsessions[0].execute("rm -f %s" % self.fname)
        applianceShellToCli(self.spsessions[0])

        self.step.genStep("Verify wan0 couldn't renew the IP since it expires the lease time.")
        response = self.spsessions[0].execute("show interfaces wan0")
        ip = re.findall("IPv4 address.*?([0-9.]+)", response)
        assert_false(ip, "Expected result is no ip address now!")

        self.step.genStep("Verify wan0 is down via /var/log/messages")
        #From /var/log/messages:
        #Feb  2 06:07:15 2016 SEL4-VX1000A tunneld[2298]: TID 139815426615072: [tunneld.NOTICE]: Received action /cn/tunneld/system/actions/override/set
        #Feb  2 06:07:15 2016 SEL4-VX1000A tunneld[2298]: TID 139815426615072: [tunneld.NOTICE]: Received DHCP OVERRIDE SET action...
        #Feb  2 06:07:15 2016 SEL4-VX1000A tunneld[2298]: TID 139815426615072: [tunneld.NOTICE]: ctun_dhcp_response_handler: [0] ifname = wan0 (string)
        #Feb  2 06:07:15 2016 SEL4-VX1000A tunneld[2298]: TID 139815426615072: [tunneld.NOTICE]: ctun_dhcp_response_handler: [1] enabled = false (bool)
        #after 8.1.4:
        # Aug  6 15:19:57 2017 SYSTEST3-VXA tunneld[10354]: TID 139719399511840: [tunneld.NOTICE]: Received action /cn/tunneld/system/actions/override/set
        # Aug  6 15:19:57 2017 SYSTEST3-VXA tunneld[10354]: TID 139719399511840: [tunneld.NOTICE]: Received OVERRIDE SET action...
        # Aug  6 15:19:57 2017 SYSTEST3-VXA tunneld[10354]: TID 139719399511840: [tunneld.NOTICE]: ctun_dhcp_response_handler: [0] ifname = wan0 (string)
        # Aug  6 15:19:57 2017 SYSTEST3-VXA tunneld[10354]: TID 139719399511840: [tunneld.NOTICE]: ctun_dhcp_response_handler: [1] is_dhcp = true (bool)
        # Aug  6 15:19:57 2017 SYSTEST3-VXA tunneld[10354]: TID 139719399511840: [tunneld.NOTICE]: ctun_dhcp_response_handler: [2] enabled = false (bool)
        assert_true("Received action /cn/tunneld/system/actions/override/set" in log)
        #assert_true("Received DHCP OVERRIDE SET action" in log or "Received OVERRIDE SET action" in log)
        assert_true(len(re.findall(r'(Received.*OVERRIDE SET action)', log)) > 0)
        if self.beyond9200:
            assert_true("ctun_dhcp_response_handler[0] ifname = wan0" in log)   # updated in <redacted-ip>
        else:
            assert_true("ctun_dhcp_response_handler: [0] ifname = wan0" in log)  # before <redacted-ip>
        #assert_true("ctun_dhcp_response_handler: [1] enabled = false" in log)
        if self.beyond9200:
            assert_true(len(re.findall(r'(ctun_dhcp_response_handler\[[0-9]+\] enabled = false)', log)) > 0)    # updated in <redacted-ip>
        else:
            assert_true(len(re.findall(r'(ctun_dhcp_response_handler: \[[0-9]+\] enabled = false)', log)) > 0)  # before <redacted-ip>

        self.step.genStep("Verify underlay tunnel (wan0 as endpoint) is down too")
        self.step.genStep("Verify overlay tunnel should remain up since underlay tunnel (endpoint as wan1) is still up.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)


    def tearDown(self):
        try:
            self.wanemsession.execute("service dhcpd start")
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
            closeWanemCliSession(self.wanemsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
