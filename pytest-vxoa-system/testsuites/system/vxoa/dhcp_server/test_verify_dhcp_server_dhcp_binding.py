import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_dhcp_binding
]
class TestVerifyDhcpServerDHCPBinding(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-50639: Verification of DHCP binding when the "Lease" expires for a specific client
		Keywords: DHCP Server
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
        self.acl_name = 'acl_dhcp_binding'
        self.dhclient_lease_file = ["/var/lib/dhclient/dhclient--eth1.lease", "/var/lib/dhclient/dhclient-eth1.leases"]


    def test_verify_dhcp_server_dhcp_binding(self):
        # Store the data
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = json_data
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("iptables -P INPUT ACCEPT")
        self.spsessions[0].execute("iptables -F")
        applianceShellToCli(self.spsessions[0])
        # Check route to get gateway ip address
        self.systemVxoaDhcpServerIcs4Temp()

        ip1 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        time.sleep(10)

        self.step.genStep("Verify lease file content")
        response = None
        for i in range(5):
            self.step.genInfo("Loop %s" % i)
            for lease_file in self.dhclient_lease_file:
                file_exist = self.tgs[0]['tgsess'].execute("locate %s" % lease_file)
                if file_exist:
                    response = self.tgs[0]['tgsess'].execute("cat %s" % lease_file)
                    self.step.genInfo("%s" % response)
                    break
                self.step.genInfo("Lease file not found")
            if response is not None:
                break
            time.sleep(2)
        assert_true(response is not None)
        ip_addresses = re.findall(r'fixed-address ([0-9]+.[0-9]+.[0-9]+.[0-9]+)', response)
        self.step.genInfo("fixed-address: %s" % ip_addresses)
        assert_true(str(ip1) in ip_addresses[-1])

        # Added iptables to binding dhcp renew request from dhcp server
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("iptables -A INPUT -i lan0 -p udp --dport 67:68 --sport 67:68 -j DROP")
        applianceShellToCli(self.spsessions[0])

        self.step.genStep('Sleep to wait for lease time expired.')
        for i in range(6):
            self.step.genInfo("The #%s minute(s)" % i)
            time.sleep(60)
        # Remove iptables to allow dhcp renew request from dhcp server
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("iptables -D INPUT -i lan0 -p udp --dport 67:68 --sport 67:68 -j DROP")
        applianceShellToCli(self.spsessions[0])
        self.restartInterface(tg=self.tgs[0], interfaceName="eth1")
        time.sleep(3)
        # Verify lease state
        self.verifyDhcpLeaseState(acuired_ip=ip1, state='active', loop=30)

    def getGatewayAddress(self, ip):
        gw = self.tgs[0]['tgsess'].execute("ip route | grep 'default via %s'" % '.'.join(re.split(r'\.', ip)[0:3])).split()[2]
        return gw

    def after(self):
        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("iptables -P INPUT ACCEPT")
        self.spsessions[0].execute("iptables -F")
        applianceShellToCli(self.spsessions[0])

    def tearDown(self):
        try:
            if self.beyond9010:
                self.delete_segments()
                self.disable_vrf()
            self.step.genStep('Restore settings.')
            self.after()
            self.restoreTgNetwork()
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)

            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("Restore configuration for tg.")
            if self.lanVlanId != 0:
                response = self.tgs[0]['tgsess'].execute("ip route")
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [y for y in response.splitlines() if 'default via' in y]))
                time.sleep(5)
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))
            else:
                response = self.tgs[0]['tgsess'].execute("ip route")
                list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [y for y in response.splitlines() if 'default via' in y]))
                static_ip = [self.tb_para["TG1_DPIP"], self.tb_para["TG3_DPIP"]]
                self.enableStaticInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO, ip=static_ip[self.interfaceNO - 1],mac=self.mac)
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


