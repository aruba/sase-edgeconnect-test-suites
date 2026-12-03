import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_broadcast_address
]
class TestVerifyDhcpServerDhcpBroadcastAddress(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-50064: Verification of "Broadcast address" from the DHCP Server
    author: lyang
    """
    def init(self):
        self.reboot_required = False
        self.skip_errors = True
        self.tgInterface = 1
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.lanVlan0Id = ''
        self.gw = ""
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.mac = self.getMacAddress(self.interfaceName)
        self.configDHCPViaOrch = False
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 3600
        self.deploymentjson_init = None
        self.interfacecontent_init = None

    def test_verify_dhcp_server_broadcast_address(self):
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
        self.spsessions[0].execute("echo '' > /var/opt/tms/dhcpd/dhcpd.leases")
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        self.verifyDHCPRequestPackageWithBcast(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1, sessioninterface=self.lanInterfaceName)
        self.after()

    def verifyDHCPRequestPackageWithBcast(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -U -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        time.sleep(1)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -f -V' % (str(tg_config[0][0]), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -f -V
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -f -V' % (str(tg_config[0][0]), self.tgInterface))
        self.step.genInfo("Sleep 15 seconds")
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        self.verifyDhcpServerMessage(messResult)

    def verifyDHCPRequestPackageWithUnicast(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -U -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        time.sleep(3)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -u -V' % (str(tg_config[0][0]), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        self.step.genInfo("Sleep 15 seconds")
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        self.verifyDhcpServerMessage(messResult)
        self.verifyDhcpClientMessages(response)
        self.acquired_ip = re.findall(r'Acquired IP: (.*)', response)[0].strip()
