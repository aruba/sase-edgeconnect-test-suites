import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.system_dhcp_server,
    pytest.mark.test_verify_dhcp_server_configuration_on_lan
]
class TestVerifyDhcpServerConfigurationOnLan(SystemVxoaDhcpServerISC4Temp, DhcpHelpers, TestCase):
    """
    VXOA-49651: Verify that DHCP server configuration on LAN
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
        self.reboot_required = False
        self.skip_errors = True

    def test_verify_dhcp_server_configuration_on_lan(self):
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


