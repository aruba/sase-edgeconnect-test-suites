import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.system_dhcp_server_compact_reg,
    pytest.mark.test_verify_dhcp_server_configuration_on_lan_with_reboot
]
class TestVerifyDhcpServerConfigurationOnLanWithReboot(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-49652: Verify that DHCP server configuration on LAN should be works after reboot appliance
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
        self.lease = 60
        self.lanVlanId = 0
        self.reboot_required = True
        self.skip_errors = True

    def test_verify_dhcp_server_configuration_on_lan_with_reboot(self):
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

        tg_config = self.get_tg_config(tg=self.tgs[0], interface=1)

        if self.reboot_required:
            self.step.genStep("Reboot appliance.")
            self.spsessions[0].execute("write memory")
            self.spsessions[0].execute("reboot")
            session.waitForAppliancesToReboot([self.spsessions[0]])
            self.spsessions[0].close()

            self.step.genInfo("Sleep 30 seconds.")
            time.sleep(30)
            self.spsessions[0] = ApplianceSession(self.sps[0])

        self.step.genStep("Verify that DHCP Server process is started")
        applianceCliToShell(self.spsessions[0])
        ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
        applianceShellToCli(self.spsessions[0])
        assert_true("/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret)
        self.step.genStep("Initiate DHCP Discover request")
        self.tgs[0]['tgsess'].execute('cd ~/dhtest-master')
        self.step.genInfo('./dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        response = self.tgs[0]['tgsess'].execute(
            './dhtest -m %s -i eth%s -V' % (str(tg_config[0][0]), self.tgInterface))
        self.step.genInfo("DHCP response: %s" % response)
        assert_true("DHCP discover sent" in response)
        assert_true("DHCP offer received" in response)
        self.after()
