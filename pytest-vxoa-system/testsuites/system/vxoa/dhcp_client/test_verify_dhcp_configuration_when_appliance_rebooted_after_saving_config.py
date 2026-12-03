import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_verify_dhcp_configuration_when_appliance_rebooted
]
class TestDhcpClientConfigurationWhenRebootedAfterSavingConfig(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49878:Verification of DHCP Client configuration when appliance is rebooted after saving the config
    author: Roxanne
    """

    def init(self):
        self.num2 = "1" + self.vxb_wan1.split(".")[1]
        self.vxb_wan1_vlan = "10.%s.%s" % (self.num2, self.vxb_wan1.split(".")[2] + "." + self.vxb_wan1.split(".")[3])
        self.vxb_wan1_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxb_wan1_vlan)[0]
        self.wan0_router = "%s1" % (re.findall(r'.*\.', self.vxb_wan0)[0])

    def test_verify_dhcp_configuration_when_appliance_rebooted(self):
        self.configVlanSubInterfaces()
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0, self.vxb_wan0_vlan)
        self.setupDHCPServer(self.wanemsessions[1], self.vxb_wan1, self.vxb_wan1_vlan)
        self.step.genStep("Enable DHCP for wan0 and wan0.10, and configure security mode: %s." % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan0', 10, self.security_mode)

        self.step.genStep("Enable DHCP for wan1 and wan1.11, and configure security mode: %s." % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan1', 11, self.security_mode)
        time.sleep(60)

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0.10', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan1', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan1.11', isStarted=True)

        self.__reboot_appliance()

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0.10', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan1', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan1.11', isStarted=True)

        self.changeStaticDeployment(vlan_id=10)
        self.__reboot_appliance()

        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=False)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0.10', isStarted=False)

        self.verifyWanInterfacesActAsDHCPClient(self.spsessions[1], "wan1", self.vxb_wan1)
        self.verifyIPAllocation(self.spsessions[1], 'wan1.11', self.vxb_wan1_vlan)

    def changeStaticDeployment(self, vlan_id):
        self.step.genStep("Modify wan0 and wan0 sub-interface to static")
        self.spsessions[1].execute("no system router rtr3")
        self.spsessions[1].execute("system router rtr3 create interface wan0 wan")
        self.spsessions[1].execute("system router rtr3 ip %s /24 nexthop %s vlan 0" % (self.vxb_wan0, self.wan0_router))
        self.spsessions[1].execute(
            "system router rtr3 ip %s /24 nexthop %s vlan %s" % (self.vxb_wan0_vlan, self.vxb_wan0_vlan_nexthp, vlan_id))

    def __reboot_appliance(self):
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[1]])
        time.sleep(50)
        self.spsessions[1] = ApplianceSession(self.sps[1])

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

    def configVlanSubInterfaces(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on Appliance B.")
        self.spsessions[1].execute("system router rtr3 ip %s /24 nexthop %s vlan 10" % (self.vxb_wan0_vlan, self.vxb_wan0_vlan_nexthp))
        self.spsessions[1].execute("system router rtr4 ip %s /24 nexthop %s vlan 11" % (self.vxb_wan1_vlan, self.vxb_wan1_vlan_nexthp))