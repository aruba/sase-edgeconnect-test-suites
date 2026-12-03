import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
from randmac import RandMac
import copy

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_dhcp_relay_in_default_segment
]
class TestDhcpRelayInDefaultSegment(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):

    """
    Verify DHCP relay works in "default" segment; dhcp server is behind head end applaince; relay queries over tunnel

    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dut = self.sps[0]
        self.relay_interface = ["lan0"]
        self.dhcpserverip = self.tgb_eth1
        self.dep_info = {"lan0": self.dhcpserverip, "lan1": self.dhcpserverip}
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.client_mac = RandMac("21:00:00:00:00:00", True)
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)
        mgmt_svcs_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dut)
        self.base_mgmt_svcs = copy.deepcopy(mgmt_svcs_data)

    def test_dhcp_relay_in_default_segment(self):
        """
        Test Steps:
        Ensure lan interfaces are in default segment.
        Setup DHCP server in default segment behind the appliance.
        Configure DHCP relay via appliance deployment and select "Common DHCP server for all segments" option.
        Verify DHCP client receiving the IPs from the server.
            -Verify DHCP relay configured in the appliance
            -Verify the flow data for bootp-dhcp app.
            -Verify the DHCP allocated IP address in DHCP client and server side.
        """
        self.Update_vrf_deployment(self.sps[0], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.DefaultSeg_id)
        self.spsessions[0].execute(" ip route %s /16 %s wan0 50 0.0.0.0" % (self.mg_subnet, self.wanem_to_sp0))
        self.step.genStep("Update management services for DHCP relay as {}".format(self.relay_interface[0]))
        mgmt_json_data = self.base_mgmt_svcs
        mgmt_json_data['dhcrelay']['srcinf'] = self.relay_interface[0]
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dut)
        self.setupDHCPServer(sess=self.dhcp_servers[0]['tgsess'], ip_addr1=self.tga_eth1, router=self.sp0_lan0_ip)
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.setupDHCPRelay(json_data, interface=self.dep_info,
                            appliance=self.dut)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        client1 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac, interface="eth1",
                                    server_ip=self.dhcpserverip, relay_ip=self.sp0_lan0_ip)
        self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')
        self.verifyDHCPStatusOnServer(self.dhcp_servers[0]['tgsess'], [self.client_mac, client1])

    def tearDown(self):
        self.step.genStep("Testcase tearDown started")
        self.spsessions[0].execute(" no ip route %s /16" % (self.mg_subnet))
        self.stopDHCPServer([self.dhcp_servers[0]["tgsess"]])
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, self.base_mgmt_svcs, self.dut)
        self.step.genInfo(self.base_dep_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data, self.dut)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.dut["name"], self.base_dep_data))
        appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data, self.dut)






