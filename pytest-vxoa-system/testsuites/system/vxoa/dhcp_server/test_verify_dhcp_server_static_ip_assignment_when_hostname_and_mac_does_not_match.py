import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.system_dhcp_server_compact_reg,
    pytest.mark.test_verify_dhcp_server_static_ip_assignment_when_hostname_and_mac_does_not_match
]
class TestVerifyDhcpServerStaticIpAssignmentWhenHostnameAndMacDoesNotMatch(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-50973: Verify that in static IP assignment if the "Hostname" and "MAC address" does not match
    with the DHCP request from client, the IP address is denied.Keyword :DHCP Server
    author: lyang
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.dns = [(lab_credentials.get('ip_0385'))]
        sys_info = getSystemInfo(self.spsessions[0])
        self.lanIp = sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0]
        self.gw = self.lanIp
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 60
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True
        self.tg_ip_address = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genInfo("TG IP: %s" % self.tg_ip_address)

        self.ipStart = self.gw.rsplit('.', 1)[0] + '.' + str(self.rangeStart)
        self.ipEnd = self.gw.rsplit('.', 1)[0] + '.' + str(self.rangeEnd)
        self.mac = self.getMacAddress(self.interfaceName)
        self.mac_01 = self.mac.rsplit(':', 1)[0] + ':01'

        self.static_1 = self.rangeEnd + 5
        self.static_ip_1 = self.gw.rsplit('.', 1)[0] + '.' + str(self.static_1)

    def test_verify_dhcp_server_static_ip_assignment_when_hostname_and_mac_does_not_match(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()
        self.host = ["systes3-tga"]
        self.staticMac = ["%s" % self.mac]
        self.staticIp = ["%s" % self.static_ip_1]
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        self.step.genInfo("Static ip: %s" % self.staticIp)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        self.step.genStep("Initiate a DHCP Discover with MAC address of %s" % self.mac)
        res_static_ip_with_mac = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], mac=self.mac,
                                                   sessioninterface=self.lanInterfaceName)
        self.step.genInfo(res_static_ip_with_mac)

        self.verifyDhcpServerMessage(res_static_ip_with_mac)
        assert_true("%s" % self.static_ip_1 in res_static_ip_with_mac)
        acquired_ip = re.findall(r'Acquired IP: (.*)', self.client_response)[0].strip()
        assert_true(str(self.static_ip_1) == str(acquired_ip))
        res_static_ip_with_mac_01 = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], mac=self.mac_01,
                                                         sessioninterface=self.lanInterfaceName)
        self.step.genStep("Initiate a DHCP Discover with MAC address of %s" % self.mac_01)
        self.step.genInfo(res_static_ip_with_mac_01)

        self.verifyDhcpServerMessage(res_static_ip_with_mac_01)
        assert_true("%s" % self.static_ip_1 not in res_static_ip_with_mac_01)
        self.verifyDhcpClientMessages(self.client_response)

        self.after()

    def verifyDHCPRequestPackage(self, session, tg, mac, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        # tcpdump -i lan0 -s 0 -c 10 udp and port 67 and port 68 -vv
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -h %s -m %s -i eth%s -V' % (self.host[0], str(mac), self.tgInterface))
        # ./dhtest -h systes3-tga -m 00:0C:29:0E:21:01 -i eth1 -V
        self.client_response = tg['tgsess'].execute(
            './dhtest -h %s -m %s -i eth%s -V' % (self.host[0], str(mac), self.tgInterface))
        time.sleep(10)
        self.step.genInfo(self.client_response)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        return messResult

    def verifyDhcpClientMessages(self, message):
        acquired_ip = re.findall(r'Acquired IP: (.*)', message)[0].strip()
        self.step.genInfo("IP range start:%s, range end:%s" % (self.rangeStart, self.rangeEnd))
        self.step.genInfo("Acquired IP:%s" % acquired_ip)
        assert_true(acquired_ip != "")
        acquired_ip_end = acquired_ip.split(".")[-1]
        assert_true(int(self.rangeStart) <= int(acquired_ip_end) <= int(self.rangeEnd))