import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_verify_dhcp_inform_message_from_client
]
class TestDhcpClientInformMessage(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49884:Verification of DHCP INFORM message request to the Server
    author: Roxanne
    """

    def init(self):
        pass

    def test_verify_dhcp_inform_message_from_client(self):
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0)
        self.step.genStep("Enable DHCP for wan0 ")
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        time.sleep(60)
        #self.verifyNoIPAllocation(self.spsessions[1], 'wan0')
        #self.verifyDHCPLogOnAppliance(self.spsessions[1], "wan0")

        self.updateDHCPServer(self.wanemsessions[0], self.vxb_wan0)
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        time.sleep(60)
        self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)

    def setupDHCPServer(self, sess, ip_addr):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')), ntp=(lab_credentials.get('ip_0527')))
        prefix = re.findall(r'.*\.', ip_addr)[0]
        subnet = '%s0' % prefix
        range_from = '%s10' % prefix
        range_to = '%s100' % prefix

        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "subnet %s netmask %s {\n"
                "range %s %s;\n"
            
                "}\n"

            % (
                    subnet, dhcpConfiguration['dhcp_netmask'],
                    range_from, range_to
                )
        )

        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")

    def updateDHCPServer(self, sess, ip_addr):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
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

    def verifyDHCPLogOnAppliance(self, sess, interface):
        self.step.genStep("Verify DHCP log on appliance")
        applianceCliToShell(sess)
        response = sess.execute("cat /var/log/messages|grep dhclient")
        """ 
        DHCPREQUEST on wan0 to 255.255.255.255 port 67
        DHCPACK from <redacted-ip>
        """
        applianceShellToCli(sess)
        if self.beyond8200:
            exist = re.search(('DHCPREQUEST for (\S+) on wan0 to 255.255.255.255 port 67'), response)
            assert_true(exist != None)
        else:
            assert_true(("DHCPREQUEST on %s to 255.255.255.255 port 67") % interface in response)
        assert_true("DHCPACK" in response)

    def verifyNoIPAllocation(self, sess, interface):
        response = sess.execute("show interface %s" % interface)
        dhcp_ip = re.findall(r'IP[v4]* address:\s+(\S+)', response)[0]
        assert_true("Netmask:" == dhcp_ip)

