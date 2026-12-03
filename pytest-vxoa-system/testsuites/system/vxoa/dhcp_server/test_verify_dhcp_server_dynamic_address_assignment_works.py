import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_dynamic_address_assignment_works
]
class TestVerifyDhcpServerDynamicAddressAssignmentWorks(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-49971: Verification of dynamic address assignment from DHCP Server to LAN clients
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
        self.lease = 100
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.lanVlanId = 0
        self.reboot_required = False
        self.skip_errors = True

    def test_verify_dhcp_server_dynamic_address_assignment_works(self):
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

        self.step.genStep("Modify configuration file of %s interface on tga which is connected to %s of appliance:" % (
        self.interfaceName, self.lanInterfaceName))
        self.enableDHCPInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO)

        self.step.genStep("Restart network on tga:")
        if self.lanVlanId != 0:
            self.restartInterface(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId))
            self.step.genStep("Check if %s.%d got an ip address." % (self.interfaceName, self.lanVlanId))
            assert_true(
                self.getInterfaceIP(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId)) != "")
        else:
            self.restartInterface(tg=self.tgs[0], interfaceName=self.interfaceName)
            self.step.genStep("Check if %s got an ip address." % self.interfaceName)
            assert_true(self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName) != "")

        tg_config = self.get_tg_config(tg=self.tgs[0], interface=1)
        self.step.genStep("Initiate DHCP Discover request")
        self.tgs[0]['tgsess'].execute('cd ~/dhtest-master')
        self.step.genInfo('./dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        response = self.tgs[0]['tgsess'].execute(
            './dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        assert_true("DHCP discover sent" in response)
        assert_true("DHCP offer received" in response)
        self.step.genInfo("DHCP response: %s" % response)
        self.after()

    def restoreTgNetwork(self, tg,defaultRoute, orig_interfacecontent, interfaceNO, interfaceName):
        self.step.genInfo("Restore configuration for tg.")
        list(map(lambda x: tg['tgsess'].execute("ip route add %s" % x), defaultRoute))
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % (
        "\r".join(orig_interfacecontent), interfaceNO))

        self.restartInterface(tg, interfaceName)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.restoreTgNetwork(self.tgs[0], self.defaultRoute, self.orig_interfacecontent,self.interfaceNO,self.interfaceName)
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


