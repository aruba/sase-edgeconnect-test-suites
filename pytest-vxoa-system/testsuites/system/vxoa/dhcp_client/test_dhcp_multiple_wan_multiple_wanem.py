import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_dhcp_multiple_wan_multiple_wanem
]
class TestDhcpClienMultiWanSubInterfacesMultiWanem(SystemVxoaDhcpClientTemp, TestCase):
    """
    dhcp_client
    author: Roxanne
    """

    def init(self):
        # set vlan ip addresss
        self.num1 = "1" + self.vxb_wan0.split(".")[1]
        self.vxb_wan0_vlan = "10.%s.%s" % (self.num1, self.vxb_wan0.split(".")[2] + "." + self.vxb_wan0.split(".")[3])

        self.num2 = "1" + self.vxb_wan1.split(".")[1]
        self.vxb_wan1_vlan = "10.%s.%s" % (self.num2, self.vxb_wan1.split(".")[2] + "." + self.vxb_wan1.split(".")[3])

        self.vxb_wan0_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxb_wan0_vlan)[0]
        self.vxb_wan1_vlan_nexthp = "%s1" % re.findall(r'.*\.', self.vxb_wan1_vlan)[0]

    def test_dhcp_multiple_wan_multiple_wanem(self):
        self.configVlanSubInterfaces()
        self.wan0_mac = self.getApplianceInterfaceMacAddress(self.spsessions[1], interface="wan0")
        self.wan1_mac = self.getApplianceInterfaceMacAddress(self.spsessions[1], interface="wan1")

        self.setupDHCPServer(self.wanemsessions[0], self.vxb_wan0, self.wan0_mac, self.vxb_wan0_vlan, self.wan0_mac)
        self.setupDHCPServer(self.wanemsessions[1], self.vxb_wan1, self.wan1_mac, self.vxb_wan1_vlan, self.wan1_mac)

        self.step.genStep("Enable DHCP for wan0 and wan0.10, and configure security mode: %s." % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan0', 10, self.security_mode)

        self.step.genStep("Enable DHCP for wan1 and wan1.11, and configure security mode: %s." % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan1', 11, self.security_mode)
        time.sleep(60)

        self.step.genStep("Verify IP allocation")
        self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)
        self.verifyIPAllocation(self.spsessions[1], 'wan1', self.vxb_wan1)
        self.verifyIPAllocation(self.spsessions[1], 'wan1.11', self.vxb_wan1_vlan)

        # self.verifyDHCPStatusOnServer(self.wanemsessions[0], self.wan0_mac, self.vxb_wan0)
        # self.verifyDHCPStatusOnServer(self.wanemsessions[1], self.wan1_mac, self.vxb_wan1)

        # verify discover messages broadcasted from dhcp client to dhcp server by logs
        # verify peroid renew requests by logs
        # self.verifyDHCPLog()

        self.configLabelsOnSP()
        self.createOverlay()

        # send traffic through overlay?

    def configVlanSubInterfaces(self):
        self.step.genStep("Create WAN sub-interfaces with VLANs on Appliance B.")
        self.spsessions[1].execute("system router rtr3 ip %s /24 nexthop %s vlan 10" % (self.vxb_wan0_vlan, self.vxb_wan0_vlan_nexthp))
        self.spsessions[1].execute("system router rtr4 ip %s /24 nexthop %s vlan 11" % (self.vxb_wan1_vlan, self.vxb_wan1_vlan_nexthp))

    def createOverlay(self):
        deleteTunnel(self.spsessions)
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {"name": ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][1]]},
                "useBackupOnBrownout": False,
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [self.wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Wait for 30 secs.")
        time.sleep(30)

        self.step.genStep("Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        self.verifyTunnelsUpCount(self.spsessions, 3, loops=30, interval=15, passthroughinclude=False)

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_lan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            lan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s label %s" % (
                    route_name_lan[j], lan_ips[j], self.lan_labels[self.drive_data['lan_labels'][1]]))
            if i == 1:
                # system router rtr3 dhcp vlan 0 label mpls
                sess.execute("system router %s dhcp vlan 0 label %s" % (
                        route_name_wan[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                # system router rtr4 dhcp vlan 0 label internet
                sess.execute("system router %s dhcp vlan 0 label %s" % (
                    route_name_wan[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            else:
                sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")

    def verifyDHCPStatusOnServer(self, sess, mac, offered_ip):
        self.step.genStep("Verify DHCP status on server")
        dhcp_message = sess.execute("service dhcpd status")
        self.step.genInfo(dhcp_message)
        #assert_true("DHCPDISCOVER from %s" % offered_ip in dhcp_message)
        #assert_true("DHCPOFFER on %s to %s" % (offered_ip, mac) in dhcp_message)
        assert_true("DHCPREQUEST for %s" % offered_ip in dhcp_message)

    def verifyDHCPLog(self, sess):
        log = sess.execute("cat %s" % self.dhcp_log)
        assert_true("DHCPDISCOVER" in log)
        assert_true("DHCPREQUEST" in log)

    def getApplianceInterfaceMacAddress(self, sess, interface="wan0"):
        applianceCliToShell(sess)
        response = sess.execute("ifconfig %s" % interface)
        mac = re.findall(r'HWaddr (.*)', response)[0]
        self.step.genInfo("MAC: %s" % mac.strip())
        applianceShellToCli(sess)
        return mac

    def setupDHCPServer(self, sess, ip_addr1, mac1, ip_addr2, mac2):
        self.step.genStep("Setup DHCP server and start dhcpd service.")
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
                "host wan {\n"
                "hardware ethernet %s;\n"
                "fixed-address %s;\n"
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
                "host wan-vlan {\n"
                "hardware ethernet %s;\n"
                "fixed-address %s;\n"
                "}\n"
            % (
                    subnet1, dhcpConfiguration['dhcp_netmask'],
                    range1_from, range1_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address1, router1,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],

                    mac1, ip_addr1,

                    subnet2, dhcpConfiguration['dhcp_netmask'],
                    range2_from, range2_to, dhcpConfiguration['dhcp_subnet_mask'],
                    broadcast_address2, router2,
                    dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                    dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],

                    mac2, ip_addr2
                )
        )

        # log-facility local4; ?

        # create dhcp.log
        # touch /var/log/dhcp.log
        # chmod 640 /var/log/dhcp.log
        # if create the log before testing, then empty the data when dhcpd service restart
        sess.execute("mv -f /etc/dhcp/dhcpd.conf /etc/dhcp/dhcpd.conf.bak")
        sess.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)

        self.step.genInfo(configure_content)
        sess.execute("service dhcpd restart")
        # service rsyslog restart
        # service dhcpd restart

    def stopDHCPServer(self, sess):
        self.step.genStep("Stop dhcp service.")
        sess.execute("mv -f /etc/dhcp/dhcpd.conf.bak /etc/dhcp/dhcpd.conf")
        sess.execute("service dhcpd stop")
        #sess.execute("rm -f %s" % self.dhcp_log)

    def removeMGMTRouteOnAppliance(self):
        self.step.genStep("Remove management route on appliance.")
        data = {"mgmt":[]}
        appliancePostBySp(RestURL.NETWORK_ROUTES, data, self.sps[1])