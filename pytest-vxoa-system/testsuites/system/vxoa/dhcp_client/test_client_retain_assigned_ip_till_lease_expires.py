import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import datetime
import time

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_client_retain_assigned_ip_till_lease_expires
]
class TestDhcpClientRetainAsssignedIPTillLeaseExpires(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49887:Verify that Client retains the assigned IP address till the lease expires even if the DHCP Server is rebooted
    author: Roxanne
    """

    def init(self):
        pass

    def test_client_retain_assigned_ip_till_lease_expires(self):
        self.configVlanSubInterfaces()
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0, self.vxb_wan0_vlan)
        self.writeDHCPLogOnClient(self.spsessions[1])
        self.enableDHCP(self.spsessions[1], self.sps[1], 'wan0')
        time.sleep(60)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)

        self.step.genStep("Reboot DHCP Server")
        self.wanemsessions[0].execute("service dhcpd restart")

        # check log, the time between second request and first request should larger than 50% lease time
        log = self.saveDHCPLogOnClient(self.spsessions[1])
        self.verifyDHClientRequest("wan0", self.dhcp_vxb_wan0_ip, log)

        # continue use the ip, compare two ip
        assert_equal(self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0), self.dhcp_vxb_wan0_ip)

        self.writeDHCPLogOnClient(self.spsessions[1])
        #enable dhcp wan0.10
        self.spsessions[1].execute('system router rtr3 dhcp vlan 10 security-mode 1')
        self.spsessions[1].execute('system router rtr3 dhcp vlan 10 outbound-max-bw 2000')
        time.sleep(60)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxb_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

        self.step.genStep("Reboot DHCP Server")
        self.wanemsessions[0].execute("service dhcpd restart")

        # check log, the time between second request and first request should not larger than 50% lease time
        log = self.saveDHCPLogOnClient(self.spsessions[1])
        self.verifyDHClientRequest("wan0.10", self.dhcp_vxb_wan0_vlan_ip, log)
        assert_equal(self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan), self.dhcp_vxb_wan0_vlan_ip)

    def setupDHCPServer(self, sess, ip_addr1, ip_addr2):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
        # offshore9, 10.19.206.1. <redacted-ip>
        dhcpConfiguration = self.getDhcpConfigurationFromIp(ip_addr1, startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')), ntp=(lab_credentials.get('ip_0527')))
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

    def verifyDHClientRequest(self, interface, ipaddr, log):
        self.step.genStep("Check the time between second request and first request is approach 50s")
        router = "%s1" % (re.findall(r'.*\.', ipaddr)[0])
        if self.beyond8200:
            # DHCPREQUEST for <redacted-ip> on wan0 to 255.255.255.255 port 67
            # DHCPOFFER of <redacted-ip> from <redacted-ip>
            assert_true(("DHCPREQUEST for %s on %s to 255.255.255.255 port 67") % (ipaddr, interface) in log)
            assert_true("DHCPOFFER of %s from %s" %(ipaddr, router) in log)
        else:
            # DHCPREQUEST on wan0 to 255.255.255.255 port 67
            # DHCPOFFER of <redacted-ip> from <redacted-ip>
            assert_true(("DHCPREQUEST on %s to 255.255.255.255 port 67") % interface in log)
            assert_true("DHCPOFFER of %s from %s" %(ipaddr, router) in log)

        lines = log.splitlines()
        request_data = []
        d = []

        for line in lines:
            if self.beyond8200:
                if "DHCPREQUEST for %s on %s" % (ipaddr, interface) in line:
                    request_data.append(line)
            else:
                if "DHCPREQUEST on %s" % interface in line:
                    request_data.append(line)

        for temp in request_data:
            d.append(temp.split()[2])

        d1 = time.mktime(time.strptime(d[-1], '%H:%M:%S'))
        d0 = time.mktime(time.strptime(d[0], '%H:%M:%S'))
        self.step.genInfo("first request:%s, second request: %s, diff: %s" % (d[0], d[-1], d1-d0))
        assert_true(40 <= (d1-d0) <= 60)



