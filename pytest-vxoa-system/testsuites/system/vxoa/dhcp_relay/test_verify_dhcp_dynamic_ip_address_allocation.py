import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_verify_dhcp_dynamic_ip_address_allocation
]
class TestDhcpRelayAllocation(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_05:Verification of dynamic IP address allocation of DHCP Client through
                  the DHCP Relay configured on appliance

    author: Roxanne
    """
    def init(self):
        self.vxb_wan0 = self.sp2wan0
        self.vxb_lan0 = self.sp2lan0
        self.dhcpserver = [self.wm1_eth2]
        self.tgb_mac = self.__getTgMacAddress()
        self.dhcpclient = self.tgs[1]
        self.base_mgmt_svcs = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.sps[1])

    def test_verify_dhcp_dynamic_ip_address_allocation(self):

        self.step.genStep("configure mgmt route on ecvb")
        self.addMGMTRouteOnAppliance()
        self.step.genStep("configure dhcp relay on ecvb")
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()

        self.step.genStep("configure dhcprelay in management service page in appliance b as wan0")
        self.step.genStep("base_mgmt_svcs: %s" % self.base_mgmt_svcs)
        mgmt_json_data = copy.deepcopy(self.base_mgmt_svcs)
        mgmt_json_data['dhcrelay']['srcinf'] = "wan0"
        self.step.genStep("mgmt_json_data: %s" % mgmt_json_data)
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[1])
        time.sleep(30)
        self.step.genStep("configure dhcp server on wanem1")
        self.setupDHCPServer(self.wanemsession, self.wm1_eth2, self.tgb_eth1)
        self.step.genStep("enable tgb1 dhcp interface")
        self.enableDHCPInterfaceOnTG(tg=self.tgs[1], interfaceNO=1)
        self.step.genStep("add route on tgb1")
        self.addRouteOnTG()
        # initiate discover message
        self.tgs[1]['tgsess'].execute("ifdown eth1")
        time.sleep(5)
        self.tgs[1]['tgsess'].execute("ifup eth1")
        self.tgb_eth1_dhcp = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]['tgsess'])
        self.verifyRelayFunctionalityOnClient()
        self.verifyDHCPStatusOnServer(self.wanemsession)
        # verify flow : bootp-dhcp, 67, pass-through
        self.verifyFlow(self.vxb_wan0, self.wm1_eth2, self.passthrough)

        self.stopDHCPServer(self.wanemsession)
        self.restoreStaticInterfaceOnTG(tg=self.tgs[1], interfaceNO=1)
        # Verify that after expiry of 75% of the lease timer, DHCP Client tries to renew the lease period.

        # change dhcp server to tga
        self.dhcpserver = [self.tga_eth1]
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()

        self.step.genStep("configure dhcprelay in management service page in appliance b as wan0")
        self.step.genStep("mgmt_json_data: %s" % mgmt_json_data)
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[1])
        time.sleep(30)
        # setup tga as dhcp server
        self.setupDHCPServer(self.tgs[0]['tgsess'], self.tga_eth1, self.tgb_eth1)
        # enable tgb dhcp interface
        self.enableDHCPInterfaceOnTG(tg=self.tgs[1], interfaceNO=1)
        # add route on tgb
        self.addRouteOnTG()

        # create tunnel between ecva and ecvb
        self.createTunnels()
        time.sleep(100)
        assert_true(self.verifyTunnelStatus("Up - Active"))
        # configure mgmt route on ecvb
        self.addMGMTRouteOnAppliance()

        # tgb need much time to get dhcp ip address
        self.tgs[1]['tgsess'].execute("ifdown eth1")
        self.tgs[1]['tgsess'].execute("ifup eth1")
        self.tgb_eth1_dhcp = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]['tgsess'])
        self.clearFlows()
        self.verifyRelayFunctionalityOnClient()
        self.verifyDHCPStatusOnServer(self.tgs[0]['tgsess'])
        self.step.genInfo("Wait 60s make sure flow stable.")
        time.sleep(60)
        # verify flow : bootp-dhcp, 67, tunnel
        self.verifyFlow(self.vxb_wan0, self.tga_eth1, self.tunnel_name[3])

    def __getTgMacAddress(self):
        response = self.tgs[1]["tgsess"].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth1")
        #mac = re.findall(r'HWADDR="(.*)"', response)[0]
        mac = re.findall(r'HWADDR=(.*)\r\n', response)[0]
        self.step.genInfo("MAC: %s" % mac)
        return mac

    def verifyRelayFunctionalityOnClient(self):
        # verify discover, offer, request, ack
        self.step.genStep("From the LAN client initiate DHCP Discover message")
        dhcp_message = self.tgs[1]["tgsess"].execute("/root/dhtest-master/dhtest -i eth1 -m  %s" % self.tgb_mac)
        self.step.genInfo(dhcp_message)
        """
            DHCP discover sent	 - Client MAC : 00:0c:29:7a:c1:75
            DHCP offer received	 - Offered IP : <redacted-ip>
            DHCP request sent	 - Client MAC : 00:0c:29:7a:c1:75
            DHCP ack received	 - Acquired IP: <redacted-ip>
        """
        assert_true("DHCP discover sent" in dhcp_message)
        assert_true("DHCP offer received" in dhcp_message)
        assert_true("DHCP request sent" in dhcp_message)
        assert_true("DHCP ack received" in dhcp_message)
        assert_true("Offered IP : %s" % self.tgb_eth1_dhcp in dhcp_message)
        assert_true("Acquired IP: %s" % self.tgb_eth1_dhcp in dhcp_message)

    def verifyDHCPStatusOnServer(self, sess):
        self.step.genStep("Verify DHCP status on server")
        #dhcp_message = sess.execute("service dhcpd status")  # offshore8
        dhcp_message = sess.execute("grep -r 'DHCPDISCOVER from' /var/log/messages -1 | tail -2")
        self.step.genInfo(dhcp_message)
        assert_true("DHCPDISCOVER from %s" % self.tgb_mac in dhcp_message)
        assert_true("DHCPOFFER on %s to %s" % (self.tgb_eth1_dhcp, self.tgb_mac) in dhcp_message)

    def addRouteOnTG(self):
        self.step.genStep("Add route on tgb for keep connection to your computer. ")
        gateway = self.getGateway(tgsession=self.tgs[1]["tgsess"])
        self.step.genInfo("Get gateway ip address:%s" % gateway)
        self.addRouteForTg(tgsession=self.tgs[1]["tgsess"], gateway=gateway)

    def abortTraffic(self):
        self.step.genStep("Reset flows.")
        self.spsessions[1].execute('active-flows reset-all')
        time.sleep(5)

    def restoreDeployment(self):
        self.step.genStep("Restoring configuration")
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, self.base_mgmt_svcs, self.sps[1])
        self.stopDHCPServer(self.tgs[0]['tgsess'])
        self.restoreStaticInterfaceOnTG(tg=self.tgs[1], interfaceNO=1)
        deleteTunnel(self.spsessions)
        self.removeMGMTRouteOnAppliance()