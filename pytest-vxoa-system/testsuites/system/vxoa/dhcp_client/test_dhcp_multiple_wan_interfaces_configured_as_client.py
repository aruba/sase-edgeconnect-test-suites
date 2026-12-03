import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_dhcp_multiple_wan_interfaces_configured_as_client
]
class TestDhcpClientConfiguredMultipleWanInterfacesConfiguredAsClient(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49889:Verify the DHCP Client functionality when multiple WAN interfaces are configured as DHCP Client
    author: Roxanne
    Multiple DHCP Servers are configured connecting the appliance WAN interfaces
    1.Configure WAN0 and WAN1 interfaces as DHCP Clients.
    2.Verify the IP address assignments on WAN0 and WAN1 interfaces.
    """
    def init(self):
        pass

    def test_dhcp_multiple_wan_interfaces_configured_as_client(self):
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0)
        self.setupDHCPServer(self.wanemsessions[1], self.vxb_wan1)
        self.writeDHCPLogOnServer(self.wanemsessions[0])
        self.writeDHCPLogOnServer(self.wanemsessions[1])
        self.step.genStep("Enable DHCP for wan0 and wan1 ")
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan1')

        time.sleep(60)

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0", isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan1", isStarted=True)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan1_ip = self.verifyIPAllocation(self.spsessions[1], 'wan1', self.vxb_wan1)

        self.vxb_wan0_mac = self.getApplianceInterfaceMacAddress(self.spsessions[1], interface="wan0")
        self.vxb_wan1_mac = self.getApplianceInterfaceMacAddress(self.spsessions[1], interface="wan1")

        log1 = self.saveDHCPLogOnServer(self.wanemsessions[0])
        self.verifyDHCPStatusOnServer(self.dhcp_vxb_wan0_ip, self.vxb_wan0_mac, log1)
        log2 = self.saveDHCPLogOnServer(self.wanemsessions[1])
        self.verifyDHCPStatusOnServer(self.dhcp_vxb_wan1_ip, self.vxb_wan1_mac, log2)

    def setupDHCPServer(self, sess, ip_addr):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        # offshore9, 10.19.206.1. <redacted-ip>, <redacted-ip>
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')), ntp=(lab_credentials.get('ip_0527')))
        prefix = re.findall(r'.*\.', ip_addr)[0]
        subnet = '%s0' % prefix
        range_from = '%s10' % prefix
        range_to = '%s100' % prefix
        broadcast_address = '%s255' % prefix
        router = '%s1' % prefix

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

            % (
                    subnet, dhcpConfiguration['dhcp_netmask'],
                    range_from, range_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address, router,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time']
                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")