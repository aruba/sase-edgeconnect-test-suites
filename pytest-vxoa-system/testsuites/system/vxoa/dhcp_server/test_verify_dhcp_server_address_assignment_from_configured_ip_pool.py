import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.system_dhcp_server_compact_reg,
    pytest.mark.test_verify_dhcp_server_address_assignment_from_configured_ip_pool
]
class TestVerifyDhcpServerAddressAssignmentFromConfiguredIpPool(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-50115: Verify that IP assignment is from the configured address pool and the subnet only.
		Keywords:DHCP Server
    author: lyang
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.tgInterface = 1
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 3600
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True
        self.rangeChanged = True

    def test_verify_dhcp_server_address_assignment_from_configured_ip_pool(self):
        # save init configuration before every changes
        self.orig_interfacecontent = self.tgs[0]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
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
        self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName)
        self.verifyDHCPReleasePackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName)
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page with different ip range" % self.lanInterfaceName)
        self.rangeStart = 141
        self.rangeEnd = 145
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        time.sleep(5)
        self.verifyDHCPRequestPackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=1,
                                      sessioninterface=self.lanInterfaceName)

        self.after()

    def verifyDhcpClientMessages(self, message):
        acquired_ip = re.findall(r'Acquired IP: (.*)', message)[0].strip()
        self.step.genInfo("IP range start:%s, range end:%s")
        self.step.genInfo("Acquired IP:%s" % acquired_ip)
        assert_true(acquired_ip != "")
        acquired_ip_end = acquired_ip.split(".")[-1]
        assert_true(int(self.rangeStart) <= int(acquired_ip_end) <= int(self.rangeEnd))

    def restoreTgNetwork(self, tg,defaultRoute, orig_interfacecontent, interfaceNO, interfaceName):
        self.step.genInfo("Restore configuration for tg.")
        list(map(lambda x: tg['tgsess'].execute("ip route add %s" % x), defaultRoute))
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
        "\r".join(orig_interfacecontent), interfaceNO))

        self.restartInterface(tg, interfaceName)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)
            self.step.genStep("Restore TG network.")
            self.restoreTgNetwork(self.tgs[0], self.defaultRoute, self.orig_interfacecontent,self.interfaceNO,self.interfaceName)

            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


