import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers


pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_exclude_unavailable_options_when_request_renew
]
class TestVerifyDhcpServerExcludeUnavailableOptions(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-52157:
    Verify that if the DHCP option requested from the Client is un-available,
    Server should exclude the option in the response message.Keyword: DHCP Server
    author: lyang
    """

    def init(self):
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
        self.lease = 300
        self.deploymentjson_init = None
        self.interfacecontent_init = None
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_verify_dhcp_server_exclude_unavailable_options_when_request_renew(self):
        # Store the data
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = json_data
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()

        # Check route to get gateway ip address
        self.systemVxoaDhcpServerIcs4Temp()

        ip1 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        gateway1 = self.getGatewayAddress(ip1)
        self.step.genStep("First time the gateway address is: %s" % gateway1)

        # Verify dns server
        res = self.tgs[0]['tgsess'].execute("cat /etc/resolv.conf")
        dns = re.findall(r'nameserver (.*)', res)[0].strip()
        self.step.genInfo("First time the dns is : %s" % dns)
        assert_true(dns in self.dns)
        # Verify lease time
        response = self.getDhcpClientLeases(self.tgs[0], self.dhclient_lease_file)
        lease = re.findall(r'dhcp-lease-time (\d+)', response)
        self.step.genInfo("default lease time: %s" % lease)
        assert_true(str(self.lease) == lease[-1])

        # Run second time
        self.lease = 600
        self.gw = '.'.join(re.split(r'\.', ip1)[0:3]) + ".100"
        self.dns = [(lab_credentials.get('ip_3107'))]

        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep(
            "Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)" % self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        self.step.genStep('Sleep to wait for dhcp renew.')
        time.sleep(6 * 60)
        ip2 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        gateway2 = self.getGatewayAddress(ip2)
        self.step.genStep("Second time the gateway address is: %s" % gateway2)

        # Check as expected and changed
        assert_equal(gateway1, json_data["modeIfs"][0]["applianceIPs"][0]['ip'])
        assert_equal(gateway2, self.gw)

        assert_not_equal(gateway1, gateway2)

        # Verify dns server
        res = self.tgs[0]['tgsess'].execute("cat /etc/resolv.conf")
        dns = re.findall(r'nameserver (.*)', res)[0].strip()
        self.step.genInfo("Second time the dns is %s" % dns)
        assert_true(dns in self.dns)
        # Verify lease time
        response = self.getDhcpClientLeases(tg=self.tgs[0], dhclient_lease_file=self.dhclient_lease_file)
        assert_true(response is not None)
        lease = re.findall(r'dhcp-lease-time (\d+)', response)
        self.step.genInfo("Second time the lease time is %s" % lease)
        assert_true(str(self.lease) == lease[-1])

    def getGatewayAddress(self, ip):
        gw = \
            self.tgs[0]['tgsess'].execute(
                "ip route | grep 'default via %s'" % '.'.join(re.split(r'\.', ip)[0:3])).split()[
                2]
        return gw

    def after(self):
        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.after()
            self.restoreTgNetwork()
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("Restore configuration for tg.")
            if self.lanVlanId != 0:
                response = self.tgs[0]['tgsess'].execute("ip route")
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x),
                    [y for y in response.splitlines() if 'default via' in y]))
                time.sleep(5)
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))
            else:
                response = self.tgs[0]['tgsess'].execute("ip route")
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x),
                    [y for y in response.splitlines() if 'default via' in y]))
                static_ip = [self.tb_para["TG1_DPIP"], self.tb_para["TG3_DPIP"]]
                self.enableStaticInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO,
                                           ip=static_ip[self.interfaceNO - 1], mac=self.mac)
                self.tgs[0]['tgsess'].execute("ifdown %s" % self.interfaceName)
                self.tgs[0]['tgsess'].execute("ifup %s" % self.interfaceName)
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))

            self.tgs[0]['tgsess'].execute_async("ifdown eth0; ifup eth0")
            while True:
                res = self.tgs[0]['tgsess'].execute_completed()
                if res: break;
                time.sleep(1)

            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
