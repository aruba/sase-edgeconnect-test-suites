import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_verify_dhcp_rebind_process_when_server_unresponsive,
    pytest.mark.skip()
]
class TestDhcpClientRebindProcess(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49888:Verify DHCP Client Rebind process when the DHCP Server is un-responsive
    author: Roxanne

    bug: vxoa-49051
    """

    def init(self):
        pass

    def test_verify_dhcp_rebind_process_when_server_unresponsive(self):
        self.configVlanSubInterfaces()
        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0, self.vxb_wan0_vlan)
        self.writeDHCPLogOnClient(self.spsessions[1])
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan0', 10, self.security_mode)
        time.sleep(60)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

        log = self.saveDHCPLogOnClient(self.spsessions[1])
        self.verifyDHClientStatus('wan0', self.dhcp_vxb_wan0_ip, log)
        self.verifyDHClientStatus('wan0.10', self.dhcp_vxb_wan0_vlan_ip, log)

        #stop dhcp server
        self.step.genStep("Stop DHCP server")
        self.wanemsessions[0].execute("service dhcpd stop")

        self.step.genStep("Wait > T1+T2")
        time.sleep(130)

        self.writeDHCPLogOnClient(self.spsessions[1])
        # start dhcp server again
        self.step.genStep("Start DHCP server")
        self.wanemsessions[0].execute("service dhcpd start")

        # bug?
        time.sleep(120)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

        log = self.saveDHCPLogOnClient(self.spsessions[1])
        self.verifyDHClientStatus('wan0', self.dhcp_vxb_wan0_ip, log)
        self.verifyDHClientStatus('wan0.10', self.dhcp_vxb_wan0_vlan_ip, log)

        self.verifyLeaseFile(self.spsessions[1], "wan0")
        self.verifyLeaseFile(self.spsessions[1], "wan0.10")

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