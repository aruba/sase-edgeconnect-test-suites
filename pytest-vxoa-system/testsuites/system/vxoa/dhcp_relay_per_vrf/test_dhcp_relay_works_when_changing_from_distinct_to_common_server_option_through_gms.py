import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
from randmac import RandMac

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_dhcp_relay_when_changing_from_distinct_to_common_server_through_gms
]
class TestDhcpRelayWhenChangingFromDistinctToCommonServerThroughGms(SystemVxoaDhcpRelayPerVrfTemp,
                                                                         DhcpHelpers, TestCase):
    """
    Verify dhcp relay works when changing from distinct to common server option through GMS.

    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dut = self.sps[0]
        self.relay_interface = ["lan0", "lan1"]
        self.dhcpserverip = self.tgb_eth1
        self.dep_info = {"lan0": self.dhcpserverip, "lan1": self.dhcpserverip}
        self.redSeg_id = self.get_segment_id(segment=self.segments[0])
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.client_mac = RandMac()
        self.client_mac2 = RandMac()
        base_dep_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0])
        self.base_dep_data = copy.deepcopy(base_dep_data)
        base_dep_data2 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[1])
        self.base_dep_data2 = copy.deepcopy(base_dep_data2)
        mgmt_svcs_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dut)
        self.base_mgmt_svcs = copy.deepcopy(mgmt_svcs_data)
        self.spsessions[0].execute(" ip route %s /16 %s wan0 50 0.0.0.0" % (self.mg_subnet, self.wanem_to_sp0))

    def test_dhcp_relay_when_changing_from_distinct_to_common_server_through_gms(self):
        """
        Test Steps:
        Create non-default segment and assign to lan1 interface.
        Assign default segment and assign to lan0 interface.
        Configure DHCP relay by selecting Distinct DHCP server per segment for all segments through GMS.
        Setup DHCP server for both default and non-default segments behind the appliance on the other end.
        Change DHCP relay option from Distinct to common server through GMS

        Verify DHCP clients receiving the IPs from the servers in the appropriate vrf segments.
            -Verify DHCP relay configured in the appliance
            -Verify the flow data for bootp-dhcp app.
            -Verify the DHCP allocated IP address in DHCP client and server side.
        """
        self.Update_vrf_deployment(self.sps[0], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[0], "lan1", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.redSeg_id)
        json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0])
        self.setupDHCPRelay(json_data, interface=self.dep_info, appliance=self.dut,
                            nepk=self.nepk_list[0], orchestrator=True, per_segment=True)
        self.setupDHCPServer(sess=self.dhcp_servers[0]['tgsess'], ip_addr1=self.tga_eth1, ip_addr2=self.tga_eth2,
                             router=[self.sp0_lan0_ip, self.sp0_lan1_ip], multi_subnets=True)
        self.step.genStep("Change from distinct to common DHCP server option through GMS")
        new_json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0])
        self.setupDHCPRelay(new_json_data, interface=self.dep_info, appliance=self.dut,
                            nepk=self.nepk_list[0], orchestrator=True, conf_change=False)
        self.step.genStep("Update management services for DHCP relay as {}".format(self.relay_interface[0]))
        mgmt_json_data = self.base_mgmt_svcs
        mgmt_json_data['dhcrelay']['srcinf'] = self.relay_interface[0]
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dut)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        client1 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac, interface="eth1",
                                    server_ip=self.dhcpserverip, relay_ip=self.sp0_lan0_ip)
        self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')
        self.verifyDHCPStatusOnServer(self.dhcp_servers[0]['tgsess'], [self.client_mac, client1])
        client2 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac2, interface="eth2",
                                    server_ip=self.dhcpserverip, relay_ip=self.sp0_lan0_ip)
        self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')

        self.verifyDHCPStatusOnServer(self.dhcp_servers[0]['tgsess'], [self.client_mac2, client2])

    def tearDown(self):
        self.step.genStep("Testcase tearDown started")
        self.spsessions[0].execute("no ip route %s /16" % (self.mg_subnet))
        self.stopDHCPServer([self.dhcp_servers[0]["tgsess"]])
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, self.base_mgmt_svcs, self.dut)
        self.step.genInfo(self.base_dep_data)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0], self.base_dep_data)
        self.step.genInfo(self.base_dep_data2)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[1], self.base_dep_data2)





