import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_dhcp_functionality_when_appliance_rebooted
]
class TestDhcpClientFunctionalityWhenRebooted(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49885:Verification of DHCP Client functionality when the appliance is rebooted
    author: Roxanne
    """

    def init(self):
        self.vmInst = VmWareTools(self.drive_data['vm_host'][0], self.drive_data['vm_host'][1],
                                  self.drive_data['vm_host'][2], self.drive_data['vm_host'][3])

    def test_dhcp_functionality_when_appliance_rebooted(self):
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0, 10)
        self.step.genStep("Enable DHCP for wan0")
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        time.sleep(60)
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)

        self.__reboot_appliance()

        self.dhcp_vxb_wan0_ip1 = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        #self.step.genStep("Shut down the appliance")
        #self.spsessions[1].execute('wr m')
        #self.spsessions[1].execute('reboot halt')
        #self.step.genStep("Wait for lease time expired")
        #time.sleep(100)
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0, 11)

        #self.__bootupAppliance()

        self.dhcp_vxb_wan0_ip2 = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)

        # find DHCPNAK, but no DHCPNAK message sent
        #self.verifyDHCPLogOnAppliance()

    def __reboot_appliance(self):
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[1]])
        time.sleep(50)
        self.spsessions[1] = ApplianceSession(self.sps[1])

    def __bootupAppliance(self):
        self.step.genStep("Login host via vsphere client.")
        self.vmInst.vSphereLogin()
        vm_name = self.drive_data['vm_name'][0]
        # "offshore9-ecvb"
        self.vmInst.vSpherePower(vm_name)
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)
        self.step.genStep("Disconnect vSphere host.")
        self.vmInst.disconnectHost()
        self.spsessions[1] = ApplianceSession(self.sps[1])

    def setupDHCPServer(self, sess, ip_addr1, num):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')),
                                                            ntp=(lab_credentials.get('ip_0527')))
        prefix1 = re.findall(r'.*\.', ip_addr1)[0]
        subnet1 = '%s0' % prefix1
        range1_from = '%s%s' % (prefix1, num)
        range1_to = '%s%s' % (prefix1, num)
        broadcast_address1 = '%s255' % prefix1
        router1 = '%s1' % prefix1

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

    def verifyDHCPLogOnAppliance(self):
        self.step.genStep("Verify DHCP log on appliance")
        applianceCliToShell(self.spsessions[1])
        response = self.spsessions[1].execute("cat /var/log/messages|grep dhclient")
        applianceShellToCli(self.spsessions[1])
        assert_true("DHCPNAK" in response)