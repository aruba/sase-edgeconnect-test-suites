import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_dhcp_release,
    pytest.mark.skip(reason="As per VXOA-63485 DHCPing is not supoorted for non def vrf")
]
class TestVerifyDhcpServerDhcpRelease(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-49972: Verification of DHCP process when "DHCP RELEASE" message received by the DHCP Server
    author: lyang
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 60
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True

    def test_verify_dhcp_server_dhcp_release(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1, sessioninterface=self.lanInterfaceName)
        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1, sessioninterface=self.lanInterfaceName)
        self.after()

    def verifyDHCPReleasePackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP release functionality")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V -r' % (str(tg_config[0][0]), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -r
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V -r' % (str(tg_config[0][0]), self.tgInterface))
        self.step.genInfo("Sleep 15 seconds")
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        assert_true("DHCP release sent" in response)
        assert_true("DHCP:RELEASE" in messResult or "Release" in messResult)
        if self.beyond934:
            self.step.genStep("Not verifying DHCP release functionality as only active IPs will show up Appliance UI as per defect VXOA-73011")
        else:
            self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip, state='free')
