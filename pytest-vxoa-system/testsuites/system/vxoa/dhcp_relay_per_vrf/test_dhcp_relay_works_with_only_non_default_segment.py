import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
from randmac import RandMac
import copy

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_dhcp_relay_with_only_non_default_segment
]
class TestDhcpRelayWithOnlyNonDefaultSegment(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):

    """
    Verify DHCP relay works with only "non-default" segment; dhcp server is behind head end applaince;
    relay queries over tunnel

    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dut = [self.sps[0], self.sps[1]]
        self.relay_interface = ["lan0"]
        self.dhcpserverip = self.tgb_eth1
        self.dhcpserverip2 = self.tgb2_eth1
        self.dep_info = {"lan0": self.dhcpserverip, "lan1": self.dhcpserverip2}
        self.seg_id = []
        for segment in self.segments:
            self.seg_id.append(self.get_segment_id(segment=segment))
        self.client_mac = []
        for i in range(0, 2):
            self.client_mac.append(str(RandMac("a1:ef:00:00:00:00", True)))
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut[0])
        self.base_dep_data = copy.deepcopy(base_dep_data)
        base_dep_data2 = applianceGetBySp(RestURL.DEPLOYMENT, self.dut[1])
        self.base_dep_data2 = copy.deepcopy(base_dep_data2)

    def test_dhcp_relay_with_only_non_default_segment(self):
        """
        Test Steps:
        Ensure lan interfaces(lan0, lan1) are in non-default segments.
        Setup distinct DHCP server for each segment behind the appliance.
        Configure DHCP relay via appliance deployment and select "Distinct server per segment" option.
        Verify DHCP client receiving the IPs from the server.
            -Verify DHCP relay configured in the appliance
            -Verify the flow data for bootp-dhcp app.
            -Verify the DHCP allocated IP address in DHCP client and server side.
        """
        self.Update_vrf_deployment(self.dut[0], "lan0", self.seg_id[0])
        self.Update_vrf_deployment(self.dut[1], "lan0", self.seg_id[0])
        self.Update_vrf_deployment(self.dut[0], "lan1", self.seg_id[1])
        self.Update_vrf_deployment(self.dut[1], "lan1", self.seg_id[1])
        self.setupDHCPServer(sess=self.dhcp_servers[0]['tgsess'], ip_addr1=self.tga_eth1, router=self.sp0_lan0_ip)
        self.setupDHCPServer(sess=self.dhcp_servers[1]['tgsess'], ip_addr1=self.tga_eth2, router=self.sp0_lan1_ip)
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut[0])
        self.setupDHCPRelay(json_data, interface=self.dep_info, appliance=self.dut[0], per_segment=True)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        self.step.genStep("Verify dhcp request for {}".format(self.segments[0]))
        client1 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac[0], interface="eth1",
                                              server_ip=self.dhcpserverip, relay_ip=self.sp0_lan0_ip)
        self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip, port1=67, port2=67, sp=self.dut[0], appExp='Bootp-dhcp')
        self.verifyDHCPStatusOnServer(self.dhcp_servers[0]['tgsess'], [self.client_mac[0], client1])
        self.step.genStep("Verify dhcp request for {}".format(self.segments[1]))
        client2 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac[1], interface="eth2",
                                              server_ip=self.dhcpserverip2, relay_ip=self.sp0_lan1_ip)
        self.verifyFlow(self.sp0_lan1_ip, self.dhcpserverip2, port1=67, port2=67, sp=self.dut[0], appExp='Bootp-dhcp')
        self.verifyDHCPStatusOnServer(self.dhcp_servers[1]['tgsess'], [self.client_mac[1], client2])


    def tearDown(self):
        self.step.genStep("Testcase tearDown started")
        self.stopDHCPServer([self.dhcp_servers[0]["tgsess"], self.dhcp_servers[1]["tgsess"]])
        self.step.genInfo(self.base_dep_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data, self.dut[0])
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.dut[0]["name"], self.base_dep_data))
        appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data, self.dut[0])
        self.step.genInfo(self.base_dep_data2)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data2, self.dut[1])
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.dut[1]["name"], self.base_dep_data2))
        appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data2, self.dut[1])






