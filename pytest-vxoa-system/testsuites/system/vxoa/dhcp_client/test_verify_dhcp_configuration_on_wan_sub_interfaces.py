import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_verify_dhcp_configuration_on_wan_sub_interfaces
]
class TestDhcpClientConfigurationVerification(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49877:Verification of DHCP Client configuration on the WAN sub-interfaces of appliance
    author: Roxanne
    """

    def init(self):
        self.wan0_router = "%s1" % (re.findall(r'.*\.', self.vxb_wan0)[0])

    def test_verify_dhcp_configuration_on_wan_sub_interfaces(self):
        self.configVlanSubInterfaces(vlan_id=10)
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0_vlan)
        self.step.genStep("Enable DHCP for wan0.10 ")
        self.spsessions[1].execute("no system router rtr3")
        self.spsessions[1].execute("system router rtr3 create interface wan0 wan")
        self.spsessions[1].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.vxb_wan0, self.wan0_router))
        self.spsessions[1].execute('system router rtr3 dhcp vlan 10 security-mode 0')
        self.spsessions[1].execute('system router rtr3 dhcp vlan 10 outbound-max-bw 2000')
        time.sleep(60)
        self.step.genStep("Verify IP allocation")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        #self.verifyWanInterfacesActAsDHCPClient(self.spsessions[1], "wan0.10", self.vxb_wan0_vlan)
        #show system doesn't support wan sub-interface
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0.10", isStarted=True)
        self.step.genStep("change from dhcp to static")
        self.changeStaticDeployment(vlan_id=10)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0.10", isStarted=False)

    def changeStaticDeployment(self, vlan_id):
        self.spsessions[1].execute("no system router rtr3")
        self.spsessions[1].execute("system router rtr3 create interface wan0 wan")
        self.spsessions[1].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.vxb_wan0, self.wan0_router))
        self.spsessions[1].execute(
            "system router rtr3 ip %s /24 nexthop %s vlan %s" % (self.vxb_wan0_vlan, self.vxb_wan0_vlan_nexthp, vlan_id))

    def configVlanSubInterfaces(self, vlan_id):
        self.step.genStep("Create WAN sub-interfaces with VLANs on Appliance.")
        self.spsessions[1].execute(
            "system router rtr3 ip %s /24 nexthop %s vlan %s" % (self.vxb_wan0_vlan, self.vxb_wan0_vlan_nexthp, vlan_id))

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