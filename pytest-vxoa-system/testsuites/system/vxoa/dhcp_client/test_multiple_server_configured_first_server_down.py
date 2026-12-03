import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.test_multiple_server_configured_first_server_down
]
class TestDhcpClientReleaseMessage(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49886:Verification of DHCP client functionality when multiple DHCP Servers are configured and first Server is down
    author: Roxanne
    """

    def init(self):
        self.wan0_router = "%s1" % (re.findall(r'.*\.', self.vxb_wan0)[0])
        self.tgb_eth3 = "%s20" % (re.findall(r'.*\.', self.vxb_wan0)[0])

    def test_multiple_server_configured_first_server_down(self):
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0)
        # change eth3 ip address
        self.tgs[1]['tgsess'].execute("ifconfig eth3 %s/24" % self.tgb_eth3)
        self.setupDHCPServer(self.tgs[1]['tgsess'], self.vxb_wan0)
        #self.writeDHCPLogOnClient(self.spsessions[1])
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        time.sleep(60)
        self.step.genStep("Verify IP allocation")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.wanemsessions[0].execute("service dhcpd stop")
        time.sleep(120)
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        #log = self.saveDHCPLogOnClient(self.spsessions[1])
        #self.verifyDHClientStatus('wan0', self.dhcp_vxb_wan0_ip, log)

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

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.restoreInterfaces(self.spsessions, self.sps)
            self.stopDHCPServer(self.wanemsessions[0])
            self.stopDHCPServer(self.tgs[1]['tgsess'])
            self.tgs[1]['tgsess'].execute("ifdown eth3")
            self.removeMGMTRouteOnAppliance()
            list(map(lambda x: x.close(), self.spsessions))
            list(map(lambda x: x.close(), self.wanemsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


