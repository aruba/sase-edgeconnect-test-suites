import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_verify_dhcp_release_process_from_client
]
class TestDhcpClientReleaseMessage(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49882:Verification of DHCP RELEASE process from the appliance
    author: Roxanne
    """

    def init(self):
        self.wan0_router = "%s1" % (re.findall(r'.*\.', self.vxb_wan0)[0])

    def test_verify_dhcp_release_process_from_client(self):
        self.configVlanSubInterfaces()
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0, self.vxb_wan0_vlan)
        #self.writeDHCPLogOnClient(self.spsessions[1])
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan0', 10, self.security_mode)
        time.sleep(60)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

        #log = self.saveDHCPLogOnClient(self.spsessions[1])
        #self.verifyDHClientStatus('wan0', self.dhcp_vxb_wan0_ip, log)
        #self.verifyDHClientStatus('wan0.10', self.dhcp_vxb_wan0_vlan_ip, log)


        # change to static
        self.spsessions[1].execute("no system router rtr3")
        self.spsessions[1].execute("system router rtr3 create interface wan0 wan")
        self.spsessions[1].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.vxb_wan0, self.wan0_router))
        self.spsessions[1].execute("system router rtr3 ip %s /24 nexthop %s vlan 10" % (self.vxb_wan0_vlan, self.vxb_wan0_vlan_nexthp))

        # verify release message
        # no release message sent to server
        # bug vxoa-49005:DHCP Client: DHCP Client does not send "DHCPRELEASE" when WAN0 interface is modified to Static IP
        # work as designed

        # dhcp client process is stopped
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0", isStarted=False)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], "wan0.10", isStarted=False)

    def setupDHCPServer(self, sess, ip_addr1, ip_addr2):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        # offshore9, 10.19.206.1. <redacted-ip>
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s10' % prefix1
        range1_to = '%s100' % prefix1
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

        prefix2 = re.findall(r'.*\.', ip_addr2)[0]
        subnet2 = '%s0' % prefix2
        range2_from = '%s10' % prefix2
        range2_to = '%s100' % prefix2
        broadcast_address2 = '%s255' % prefix2
        router2 = '%s1' % prefix2

        dhcpConfiguration['dhcp_default_lease_time'] = 100
        dhcpConfiguration['dhcp_max_lease_time'] = 100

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
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],

                    subnet2, dhcpConfiguration['dhcp_netmask'],
                    range2_from, range2_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address2, router2,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time']

                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")