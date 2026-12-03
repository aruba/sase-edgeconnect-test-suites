import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_dhcp_nack,
    pytest.mark.skip()
]
class TestVerifyDhcpServerDhcpNack(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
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
        self.mac_01 = self.mac.rsplit(':', 1)[0] + ':01'
        self.mac_02 = self.mac.rsplit(':', 1)[0] + ':02'
        self.mac_03 = self.mac.rsplit(':', 1)[0] + ':03'

    def test_verify_dhcp_server_dhcp_nack(self):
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

        res_mac_01 = self.verifyDHCPServerPackage(session=self.spsessions[0], tg=self.tgs[0], mac=self.mac_01,
                                                   sessioninterface=self.lanInterfaceName)
        self.step.genInfo(res_mac_01)
        assert_true("DHCP:REQUEST" in res_mac_01 or "Request" in res_mac_01)
        assert_true("NACK" in res_mac_01)
        self.after()

    def verifyDHCPServerPackage(self, session, tg, mac, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V' % (str(mac), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:01 -i eth1 -V
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V &' % (str(mac), self.tgInterface))
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        return messResult

    def verifyDHCPReleasePackage(self, session, tg, mac, sessioninterface):
        self.step.genStep("Verify DHCP release functionality")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)

        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        tg_config = self.get_tg_config(tg=tg, interface=self.tgInterface)
        self.step.genInfo('./dhtest -m %s -i eth%s -V -r' % (str(mac), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -r
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V -r' % (str(tg_config[0][0]), self.tgInterface))
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        assert_true("DHCP release sent" in response)
        assert_true("DHCP:RELEASE" in messResult or "Release" in messResult)
        self.verifyDhcpLeaseState(acuired_ip=self.acquired_ip, state='free')



