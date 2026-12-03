import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_verify_dhcp_configuration_on_wan_interface
]
class TestDhcpClientConfigurationOnWanInterfaces(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49876:Verification of DHCP Client configuration on the WAN interfaces of appliance
    author: Roxanne
    """

    def init(self):
        self.wan0_router = "%s1" % (re.findall(r'.*\.', self.vxb_wan0)[0])
        logger.info(self.wan0_router)

        self.wan1_router = "%s1" % (re.findall(r'.*\.', self.vxb_wan1)[0])

    def test_verify_dhcp_configuration_on_wan_interface(self):
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0)
        self.step.genStep("Enable DHCP for wan0")
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        time.sleep(60)
        self.verifyWanInterfacesActAsDHCPClient(self.spsessions[1], "wan0", self.vxb_wan0)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0", isStarted=True)
        self.step.genStep("change from dhcp to static")
        self.spsessions[1].execute("no system router rtr3")
        self.spsessions[1].execute("system router rtr3 create interface wan0 wan")
        logger.info(self.wan0_router)
        logger.info(self.vxb_wan0)
        self.spsessions[1].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.vxb_wan0, self.wan0_router))

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0", isStarted=False)

        self.setupDHCPServer(self.wanemsessions[1], self.vxb_wan1)
        self.step.genStep("Enable DHCP for wan1")
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan1')
        time.sleep(60)
        self.verifyWanInterfacesActAsDHCPClient(self.spsessions[1], "wan1", self.vxb_wan1)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan1", isStarted=True)
        self.step.genStep("change from dhcp to static")
        self.spsessions[1].execute("no system router rtr4")
        self.spsessions[1].execute("system router rtr4 create interface wan1 wan")
        self.spsessions[1].execute("system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.vxb_wan1, self.wan1_router))

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan1", isStarted=False)

    def setupDHCPServer(self, sess, ip_addr1):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s100' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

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
                    subnet1, dhcpConfiguration['dhcp_netmask'],
                    range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address1, router1,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time']
                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")