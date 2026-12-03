import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_dhcp_information_request
]
class TestVerifyDhcpServerDhcpInformationRequest(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-50027: Verification of DHCP NAK message from DHCP Server
    author: lyang
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.gw = ""
        self.lease = 360
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True
        self.tg_ip_address = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genInfo("TG IP: %s" % self.tg_ip_address)
        tgIp_ends = int(self.tg_ip_address.rsplit('.')[-1])
        self.rangeStart = tgIp_ends
        self.rangeEnd = tgIp_ends + 1
        self.ipStart = self.gw.rsplit('.',1)[0] + '.' + str(self.rangeStart)
        self.ipEnd = self.gw.rsplit('.',1)[0] + '.' + str(self.rangeEnd)
        self.mac = self.getMacAddress(self.interfaceName)

    def test_verify_dhcp_server_dhcp_information_request(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        sys_info = getSystemInfo(self.spsessions[0])
        self.lanIp = sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0]
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)

        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=self.lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        self.spsessions[0].execute("echo '' > /var/opt/tms/dhcpd/dhcpd.leases")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)

        res = self.verifyDHCPServerPackage(session=self.spsessions[0], tg=self.tgs[0], mac=self.mac,
                                                   sessioninterface=self.lanInterfaceName)
        self.step.genInfo(res)
        assert_true("INFORM" in res or "Inform" in res)
        assert_true("ACK" in res)
        self.after()

    def verifyDHCPServerPackage(self, session, tg, mac, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("echo '' > ~/111target.cap")
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('dhcping -i -s %s -h %s -v' % (self.lanIp, str(mac)))
        response = tg['tgsess'].execute(
            'dhcping -i -s %s -h %s -v' % (self.lanIp, str(mac)))
        self.step.genInfo("Sleep 15 seconds")
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        self.step.genInfo("%s" % response)
        assert_true("Got answer from" in response)
        return messResult