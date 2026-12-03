import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
from randmac import RandMac
import threading
import copy

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.dhcp_relay_per_vrf_scale,
    pytest.mark.test_dhcp_relay_using_common_server_for_50_users_per_segment
]
class TestDhcpRelayUsingCommonServerFor50UsersPerSegment(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    Verify dhcp relay works in "default" & "Non-default" segments using common server for all segments for 50
    users per segment

    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dhcp_client = self.tgs_info[0]
        self.dhcp_servers = [self.tgs_info[1]]
        self.dut = self.sps[0]
        self.relay_interface = ["lan0", "lan1"]
        self.dhcpserverip = self.tgb_eth1
        self.dep_info = {"lan0": self.dhcpserverip, "lan1": self.dhcpserverip}
        self.redSeg_id = self.get_segment_id(segment=self.segments[0])
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)
        base_dep_data2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.base_dep_data2 = copy.deepcopy(base_dep_data2)
        mgmt_svcs_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.dut)
        self.base_mgmt_svcs = copy.deepcopy(mgmt_svcs_data)
        self.spsessions[0].execute(" ip route %s /16 %s wan0 50 0.0.0.0" % (self.mg_subnet, self.wanem_to_sp0))

    def test_dhcp_relay_using_common_server_for_50_users_per_segment(self):
        """
        Test Steps:
        Create non-default segment and assign to lan1 interface.
        Assign default segment and assign to lan0 interface.
        Setup DHCP server in both default and non-default segments behind the appliance on the other end.
        Configure DHCP relay via appliance deployment and select "Common DHCP server for all segments" option.
        Verify DHCP clients(50 users) receiving the IPs from the servers in the appropriate vrf segments.
            -Verify DHCP relay configured in the appliance
            -Verify using dhclient in tg and flow data for bootp-dhcp app in appliance.

        """
        self.Update_vrf_deployment(self.sps[0], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[0], "lan1", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.DefaultSeg_id)
        self.step.genStep("Update management services for DHCP relay as {}".format(self.relay_interface[0]))
        mgmt_json_data = self.base_mgmt_svcs
        mgmt_json_data['dhcrelay']['srcinf'] = self.relay_interface[0]
        appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.dut)
        self.setupDHCPServer(sess=self.dhcp_servers[0]['tgsess'], ip_addr1=self.tga_eth1, ip_addr2=self.tga_eth2,
                             router=[self.sp0_lan0_ip, self.sp0_lan1_ip], multi_subnets=True)
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.setupDHCPRelay(json_data, interface=self.dep_info,
                            appliance=self.dut)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        default_seg_mac = []
        for i in range(50):
            default_seg_mac.append(RandMac("21:dd:00:00:00:00", True))
        non_default_seg_mac = []
        for j in range(50):
            non_default_seg_mac.append(RandMac("22:dd:00:00:00:00", True))
        t1 = threading.Thread(target=self.dhcp_verifications, args=(default_seg_mac, "eth1",), name="default_thread")
        t2 = threading.Thread(target=self.dhcp_verifications, args=(non_default_seg_mac, "eth2",),
                              name="non_default_thread")
        self.step.genStep("Starting thread {} 50 DHCP requests from default segments in {}"
                          .format(t1.name, self.dut["name"]))
        t1.start()
        self.step.genStep("Starting thread {} 50 DHCP requests from non-default segments in {}"
                          .format(t2.name, self.dut["name"]))
        t2.start()
        t1.join()
        t2.join()

    def dhcp_verifications(self, client_mac, interface):
        """
        Function to be called in threading:
            -Initiate dhtest from the client and verify the dhtest response and flow in appliance.
        """
        for mac in client_mac:
            self.verify_dhcp_assignment(tg=self.dhcp_client, mac=mac, interface=interface,
                                                  server_ip=self.dhcpserverip, relay_ip=self.sp0_lan0_ip)
            self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')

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
        self.step.genInfo(self.base_dep_data2)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data2, self.sps[1])
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.sps[1]["name"], self.base_dep_data2))
        appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data2, self.sps[1])






