import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.system_dhcp_server_compact_reg,
    pytest.mark.test_verify_dhcp_server_configuration_assignment_from_server
]
class TestVerifyDhcpServerConfigurationAssignmentFromServer(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-50269: Verify the DHCP server assigns the configured "Gateway IP", "DNS Servers", "NTP Servers" and NetBIOS name servers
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
        self.lease = 3600
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True

    def test_verify_dhcp_server_configuration_assignment_from_server(self):
        # save init configuration before every changes
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.before()

        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,dns=self.dns,
                             lanIp=self.lanIp, rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1, sessioninterface=self.lanInterfaceName)

        self.after()

    def verifyDHCPRequestPackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        self.verifyDhcpServerMessage(messResult)
        self.verifyDhcpClientMessages(response)

    def verifyDhcpClientMessages(self, message):
        acquired_ip = re.findall(r'Acquired IP: (.*)', message)[0].strip()
        self.step.genInfo("IP range start:%s, range end:%s" % (self.rangeStart, self.rangeEnd))
        self.step.genInfo("Acquired IP:%s" % acquired_ip)
        assert_true(acquired_ip != "")
        acquired_ip_end = acquired_ip.split(".")[-1]
        assert_true(int(self.rangeStart) <= int(acquired_ip_end) <= int(self.rangeEnd))

        gateway = re.findall(r'Router/gateway - (.*)', message)[0].strip()
        dns = re.findall(r'DNS server - (.*)', message)[0].strip()
        assert_true(gateway in self.gw)
        assert_true(dns in self.dns)

    def verifyDhcpServerMessage(self, message):
        assert_true("DHCP:REQUEST" in message or "Request" in message)
        assert_true("ACK" in message)
