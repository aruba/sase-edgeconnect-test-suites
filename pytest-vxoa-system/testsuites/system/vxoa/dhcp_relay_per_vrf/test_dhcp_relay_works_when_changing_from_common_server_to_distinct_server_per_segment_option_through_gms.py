import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
from randmac import RandMac

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_dhcp_relay_when_changing_from_common_server_to_distinct_server_per_segment_through_gms
]
class TestDhcpRelayWhenChangingfromCommonServerToDistinctServerThroughGms(SystemVxoaDhcpRelayPerVrfTemp,
                                                                         DhcpHelpers, TestCase):
    """
    Verify dhcp relay works when changing from common server to distinct server per segment through GMS.
    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dut = self.sps[0]
        self.relay_interface = ["lan0", "lan1"]
        self.dhcpserverip = self.tgb_eth1
        self.dhcpserverip_2 = self.tgb2_eth1
        self.dep_info = {"lan0": self.dhcpserverip, "lan1": self.dhcpserverip_2}
        self.redSeg_id = self.get_segment_id(segment=self.segments[0])
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.client_mac = RandMac()
        self.client_mac2 = RandMac()
        base_dep_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0])
        self.base_dep_data = copy.deepcopy(base_dep_data)
        base_dep_data2 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[1])
        self.base_dep_data2 = copy.deepcopy(base_dep_data2)
        self.spsessions[0].execute(" ip route %s /16 %s wan0 50 0.0.0.0" % (self.mg_subnet, self.wanem_to_sp0))

    def test_dhcp_relay_when_changing_from_common_server_to_distinct_server_per_segment_through_gms(self):
        """
        Test Steps:
        Create non-default segment and assign to lan1 interface.
        Assign default segment and assign to lan0 interface.
        Configure DHCP relay with Common server option through GMS.
        Setup DHCP server in both default and non-default segments behind the appliance on the other end.
        Change DHCP relay from common server to "Distinct server per segment" option through GMS.
        Verify DHCP clients receiving the IPs from the servers in the appropriate vrf segments.
            -Verify DHCP relay configured in the appliance
            -Verify the flow data for bootp-dhcp app.
            -Verify the DHCP allocated IP address in DHCP client and server side.
        """
        self.step.genStep("Configure default and non-default(red) segments in lan interfaces under deployment")
        self.Update_vrf_deployment(self.sps[0], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[0], "lan1", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.redSeg_id)
        json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0])
        self.setupDHCPRelay(json_data, interface=self.dep_info, appliance=self.dut,
                            nepk=self.nepk_list[0], orchestrator=True)
        self.step.genStep("Setup DHCP servers in {}, {} .".format(self.dhcp_servers[0]["name"],
                                                                  self.dhcp_servers[1]["name"]))
        self.setupDHCPServer(sess=self.dhcp_servers[0]['tgsess'], ip_addr1=self.tga_eth1, router=self.sp0_lan0_ip)
        self.setupDHCPServer(sess=self.dhcp_servers[1]['tgsess'], ip_addr1=self.tga_eth2, router=self.sp0_lan1_ip)
        self.step.genStep("Change from common server to distinct server per segment option for {} "
                          "through orchestrator".format(self.dut["name"]))
        new_json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0])
        self.setupDHCPRelay(new_json_data, interface=self.dep_info, appliance=self.dut, per_segment=True,
                            nepk=self.nepk_list[0], orchestrator=True)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        self.step.genStep("Initiate DHCP request from the client and verify the offered IP and verify the flow in {}"
                          .format(self.dut["name"]))
        client1 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac, interface="eth1",
                                    server_ip=self.dhcpserverip, relay_ip=self.sp0_lan0_ip)
        self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')
        client2 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac2, interface="eth2",
                                    server_ip=self.dhcpserverip_2, relay_ip=self.sp0_lan1_ip)
        self.verifyFlow(self.sp0_lan1_ip, self.dhcpserverip_2, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')
        self.step.genStep("Verify the offered IP in the configured DHCP servers")
        self.verifyDHCPStatusOnServer(self.dhcp_servers[0]['tgsess'], [self.client_mac, client1])
        self.verifyDHCPStatusOnServer(self.dhcp_servers[1]['tgsess'], [self.client_mac2, client2])

    def tearDown(self):
        self.step.genStep("Testcase tearDown")
        self.spsessions[0].execute("no ip route %s /16" % (self.mg_subnet))
        self.stopDHCPServer([self.dhcp_servers[0]["tgsess"], self.dhcp_servers[1]["tgsess"]])
        self.step.genInfo(self.base_dep_data)
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0], self.base_dep_data)
        self.step.genInfo(ret)
        self.step.genInfo(self.base_dep_data2)
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[1], self.base_dep_data2)
        self.step.genInfo(ret)
