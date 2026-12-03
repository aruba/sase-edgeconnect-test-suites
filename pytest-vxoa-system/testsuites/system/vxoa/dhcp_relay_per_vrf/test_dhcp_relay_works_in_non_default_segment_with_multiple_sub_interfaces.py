import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
from randmac import RandMac
import copy
import time

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_dhcp_relay_in_non_default_segment_with_multiple_sub_interfaces
]
class TestDhcpRelayInNonDefaultSegmentWithMultipleSubInterfaces(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):

    """
    Verify DHCP relay in "non-default" in multiple sub-interfaces

    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dut = self.sps[0]
        self.relay_interface = ["lan0"]
        self.dhcpserverip = self.tgb_eth1
        self.dhcpserverip2 = self.tgb2_eth1
        self.dep_info = {"lan0": self.dhcpserverip}
        self.vlan_start = 100
        self.seg_id = []
        for segment in self.segments:
            self.seg_id.append(self.get_segment_id(segment=segment))
        self.client_mac = []
        for i in range(0, 4):
            self.client_mac.append(str(RandMac(("81:1a:00:00:00:00"), True)))
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)
        mgmt_svcs_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dut)
        self.base_mgmt_svcs = copy.deepcopy(mgmt_svcs_data)

    def test_dhcp_relay_in_non_default_segment_with_multiple_sub_interfaces(self):
        """
        Test Steps:
        Ensure lan interfaces are in non_default segments.
        Create Sub interfaces in lan0: lan0.100, lan0.101, lan0.102 and configure dhcp relay in all.
        Setup DHCP server in default segment behind the appliance.
        Verify DHCP client receiving the IPs from the server for lan0 and the configured sub interfaces.
            -Verify DHCP relay configured in the appliance
            -Verify the flow data for bootp-dhcp app.
            -Verify the DHCP allocated IP address in DHCP client and server side.
        """
        if_list = ["eth1", "eth1.100", "eth1.101", "eth1.102"]
        self.spsessions[0].execute((" ip route %s /16 %s wan0 50 0.0.0.0") % (self.mg_subnet, self.wanem_to_sp0))
        self.step.genStep("Update management services for DHCP relay as {}".format(self.relay_interface[0]))
        mgmt_json_data = self.base_mgmt_svcs
        mgmt_json_data['dhcrelay']['srcinf'] = self.relay_interface[0]
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dut)
        self.configure_sub_interface(self.nepk_list[0], list(self.dep_info.keys())[0], self.sp0_lan0_ip, 1,
                                     self.vlan_start, relay=True, server=self.dhcpserverip)
        self.configure_sub_interface(self.nepk_list[0], list(self.dep_info.keys())[0], self.sp0_lan0_ip, 2,
                                     self.vlan_start+1, relay=True, server=self.dhcpserverip2)
        lan0_sub1 = self.getIntfIP(sess=self.spsessions[0], intf="lan0.100", cli_type='spcli')
        lan0_sub2 = self.getIntfIP(sess=self.spsessions[0], intf="lan0.101", cli_type='spcli')
        lan0_sub3 = self.getIntfIP(sess=self.spsessions[0], intf="lan0.102", cli_type='spcli')
        self.Update_sub_interface_vrf_deployment(self.sps[0], "lan0", self.seg_id, ["100", "101", "102"])
        self.setupDHCPServer(sess=self.dhcp_servers[0]['tgsess'], ip_addr1=self.sp0_lan0_ip, ip_addr2=lan0_sub1,
                             router=[self.sp0_lan0_ip, lan0_sub1], multi_subnets=True)
        self.setupDHCPServer(sess=self.dhcp_servers[1]['tgsess'], ip_addr1=lan0_sub2, ip_addr2=lan0_sub3,
                             router=[lan0_sub2, lan0_sub3], multi_subnets=True)
        json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0])
        self.setupDHCPRelay(json_data, interface=self.dep_info, appliance=self.dut, nepk=self.nepk_list[0],
                            orchestrator=True)
        self.ConfigVlanOnTG(self.tg_ses[0], "eth1", 3, 100)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        self.step.genStep("Verifying the dhcp requests for lan0 and its sub interfaces")
        count = 0
        for interface in if_list[0:2]:
            client = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac[count], interface=interface,
                                                 server_ip=self.dhcpserverip, relay_ip=self.sp0_lan0_ip)
            self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')
            self.verifyDHCPStatusOnServer(self.dhcp_servers[0]['tgsess'], [self.client_mac[count], client])
            count += 1
            time.sleep(5)
        val = 2
        for interface in if_list[2::]:
            client = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac[val], interface=interface,
                                                 server_ip=self.dhcpserverip2, relay_ip=self.sp0_lan0_ip)
            self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip2, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')
            self.verifyDHCPStatusOnServer(self.dhcp_servers[1]['tgsess'], [self.client_mac[val], client])
            val += 1
            time.sleep(5)

    def tearDown(self):
        self.step.genStep("Testcase tearDown started")
        self.spsessions[0].execute(" no ip route %s /16" % (self.mg_subnet))
        self.stopDHCPServer([self.dhcp_servers[0]["tgsess"]])
        self.remove_vlan_in_tg(self.tg_ses[0], "eth1", 3, 100)
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, self.base_mgmt_svcs, self.dut)
        self.step.genInfo(self.base_dep_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data, self.dut)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.dut["name"], self.base_dep_data))
        appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data, self.dut)






