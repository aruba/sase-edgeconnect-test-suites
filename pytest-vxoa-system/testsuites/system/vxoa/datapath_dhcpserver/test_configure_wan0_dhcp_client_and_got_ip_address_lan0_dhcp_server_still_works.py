import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router_sanity,
    pytest.mark.datapath_sanity_dhcp,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestConfigureWan0DhcpClientAndGotIpAddressLan0DhcpServerStillWorks
]
class TestConfigureWan0DhcpClientAndGotIpAddressLan0DhcpServerStillWorks(SystemVxoaDhcpServerTemp, DhcpHelpers, TestCase):
    """
    vxoa-3402:Configure wan0 dhcp client and got ip address that lan0 dhcp server still works
    author: ytan
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 100
        self.deploymentjson_init = None
        self.interfacecontent_init = None
        self.wanemsession = createWanemCliSession(0)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def before(self):
        self.step.genStep('Configure dhcp server and enable dhcp client on wan0')
        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["SP1_APPIP"])
        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
        configure_content = (
            "ddns-update-style interim;\n"
            "ignore client-updates;\n"
            "subnet %s netmask %s {\n"
                "range %s %s;\n"
                "option subnet-mask %s;\n"
                "option broadcast-address %s;\n"
                "option routers %s;\n"
                "option domain-name-servers %s;\n"
                "option ntp-servers %s;\n"
                "default-lease-time %s;\n"
                "max-lease-time %s;\n"
            "}\n"
            %(dhcpConfiguration['dhcp_subnet'],dhcpConfiguration['dhcp_netmask'],dhcpConfiguration['dhcp_range_from'],dhcpConfiguration['dhcp_range_to'],
            dhcpConfiguration['dhcp_subnet_mask'],dhcpConfiguration['dhcp_boardcast'],dhcpConfiguration['dhcp_router'],dhcpConfiguration['dhcp_dns'],dhcpConfiguration['dhcp_ntp'],
            dhcpConfiguration['dhcp_default_lease_time'],dhcpConfiguration['dhcp_max_lease_time'])
        )

        self.wanemsession.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        self.wanemsession.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        self.wanemsession.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        self.wanemsession.execute("service dhcpd restart")

        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        time.sleep(60)

        self.step.genStep("Verify wan0 could receive IPs via DHCP.")
        response = self.spsessions[0].execute("show interfaces wan0")
        ip = re.findall("IPv4 address.*?([0-9.]+)", response)[0]
        self.step.genInfo("Get dhcp assigned ip address for wan0: " + ip)

    def after(self):
        self.step.genStep("Stop service dhcpd on wanem.")
        self.wanemsession.execute("mv -f /etc/dhcpd.conf.bak /etc/dhcpd.conf")
        self.wanemsession.execute("service dhcpd stop")
        self.step.genStep("Restore wan0 configuration.")
        self.restoreInterfaces([self.spsessions[0]], [self.sps[0]])
        closeWanemCliSession(self.wanemsession)

    def test_ConfigureWan0DhcpClientAndGotIpAddressLan0DhcpServerStillWorks(self):
        self.systemVxoaDhcpServerTemp()
