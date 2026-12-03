import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_static_ip_assignment
]
class TestVerifyDhcpServerStaticIpAssignment(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-50307: Verify the "static IP assignment" functionality of DHCP server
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
        self.static_1 = self.rangeEnd + 1
        self.static_2 = self.rangeEnd + 2
        self.static_ip_1 = self.gw.rsplit('.', 1)[0] + '.' + str(self.static_1)
        self.static_ip_2 = self.gw.rsplit('.', 1)[0] + '.' + str(self.static_2)


    def test_verify_dhcp_server_static_ip_assignment(self):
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
        res_static_ip_01 = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], mac=self.mac,
                                                   sessioninterface=self.lanInterfaceName)
        self.step.genInfo(res_static_ip_01)
        self.verifyDhcpServerMessage(res_static_ip_01)
        assert_true("%s" % self.static_ip_1 in res_static_ip_01)
        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1, sessioninterface=self.lanInterfaceName)

        self.step.genStep(
            "Configure %s as DHCP server on web deployment page:" % self.lanInterfaceName)

        self.staticIp = ["%s" % self.static_ip_2]
        self.step.genInfo("Static ip: %s" % self.staticIp)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        time.sleep(3)
        res_static_ip_02 = self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], mac=self.mac,
                                                         sessioninterface=self.lanInterfaceName)
        self.step.genInfo(res_static_ip_02)

        self.verifyDhcpServerMessage(res_static_ip_02)
        assert_true("%s" % self.static_ip_2 in res_static_ip_02)
        self.after()

    def verifyDHCPRequestPackage(self, session, tg, mac, sessioninterface):
        self.step.genStep("Verify DHCP Server functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        # tcpdump -i lan0 -s 0 -c 10 udp and port 67 and port 68 -vv
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V' % (str(mac), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:01 -i eth1 -V
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V &' % (str(mac), self.tgInterface))
        self.step.genInfo("Sleep 15 seconds")
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        return messResult

    def verifyDHCPReleasePackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP release functionality")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        tg_config = self.get_tg_config(tg=tg, interface=interfaceNO)
        self.step.genStep("Initiate DHCP Discover request")
        tg['tgsess'].execute('cd ~/dhtest-master')
        tg['tgsess'].execute('killall dhtest')
        self.step.genInfo('./dhtest -m %s -i eth%s -V -r -T 300' % (str(tg_config[0][0]), self.tgInterface))
        # ./dhtest -m 00:0C:29:0E:21:49 -i eth1 -V -r
        response = tg['tgsess'].execute(
            './dhtest -m %s -i eth%s -V -r -T 300' % (str(tg_config[0][0]), self.tgInterface))
        self.step.genInfo("Sleep 15 seconds")
        time.sleep(15)
        tg['tgsess'].execute('killall dhtest')
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        assert_true("DHCP:RELEASE" in messResult or "Release" in messResult)
