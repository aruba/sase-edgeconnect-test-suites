import pytest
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
    pytest.mark.test_dhcp_relay_using_distinct_server_for_50_users_per_segment_through_gms
]
class TestDhcpRelayUsingDistinctServerFor50UsersPerSegmentThroughGms(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers,
                                                                     TestCase):
    """
    Verify dhcp relay works in "default" & "Non-default" segments using distinct server per segment for 50
    users per segment through gms.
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
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)
        base_dep_data2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.base_dep_data2 = copy.deepcopy(base_dep_data2)
        self.spsessions[0].execute(" ip route %s /16 %s wan0 50 0.0.0.0" % (self.mg_subnet, self.wanem_to_sp0))

    def test_dhcp_relay_using_distinct_server_for_50_users_per_segment_through_gms(self):
        """
        Test Steps:
        Create non-default segment and assign to lan1 interface.
        Assign default segment and assign to lan0 interface.
        Setup DHCP server in both default and non-default segments behind the appliance on the other end.
        Configure DHCP relay via orchestrator and select "Distinct server per segment" option.
        Verify DHCP clients(50 users) receiving the IPs from the servers in the appropriate vrf segments.
            -Verify DHCP relay configured in the appliance
            -Verify using dhclient in tg and flow data for bootp-dhcp app in appliance.
        """
        self.step.genStep("Configure default and non-default(red) segments in lan interfaces under deployment")
        self.Update_vrf_deployment(self.sps[0], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[0], "lan1", self.redSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.redSeg_id)
        self.step.genStep("Setup DHCP servers in {}, {} .".format(self.dhcp_servers[0]["name"],
                                                                  self.dhcp_servers[1]["name"]))
        self.setupDHCPServer(sess=self.dhcp_servers[0]['tgsess'], ip_addr1=self.tga_eth1, router=self.sp0_lan0_ip)
        self.setupDHCPServer(sess=self.dhcp_servers[1]['tgsess'], ip_addr1=self.tga_eth2, router=self.sp0_lan1_ip)
        self.step.genStep("Configure and verify DHCP relay with distinct server per segment option in {} through GMS."
                          .format(self.dut["name"]))
        json_data = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.nepk_list[0])
        self.setupDHCPRelay(json_data, interface=self.dep_info, appliance=self.dut, per_segment=True,
                            nepk=self.nepk_list[0], orchestrator=True)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        default_seg_mac = []
        for i in range(50):
            default_seg_mac.append(RandMac())
        non_default_seg_mac = []
        for j in range(50):
            non_default_seg_mac.append(RandMac())
        t1 = threading.Thread(target=self.dhcp_verificiations, args=(default_seg_mac, "eth1", self.dhcpserverip,
                                                                    self.sp0_lan0_ip,), name="default_thread")
        t2 = threading.Thread(target=self.dhcp_verificiations, args=(non_default_seg_mac, "eth2", self.dhcpserverip_2,
                                                                    self.sp0_lan1_ip,), name="non_default_thread")
        self.step.genStep("Starting thread {} 50 DHCP requests from default segments in {}"
                          .format(t1.name, self.dut["name"]))
        t1.start()
        self.step.genStep("Starting thread {} 50 DHCP requests from non-default segments in {}"
                          .format(t2.name, self.dut["name"]))
        t2.start()
        t1.join()
        t2.join()

    def dhcp_verificiations(self, client_mac, interface, server, relay):
        """
        Function to be called in threading:
            -Initiate dhtest from the client and verify the dhtest response and flow in appliance.
        """
        for mac in client_mac:
            self.verify_dhcp_assignment(tg=self.dhcp_client, mac=mac, interface=interface,
                                                  server_ip=server, relay_ip=relay)
            self.verifyFlow(relay, server, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')

    def tearDown(self):
        self.step.genStep("Testcase tearDown")
        self.spsessions[0].execute(" no ip route %s /16" % (self.mg_subnet))
        self.stopDHCPServer([self.dhcp_servers[0]["tgsess"], self.dhcp_servers[1]["tgsess"]])
        self.step.genInfo(self.base_dep_data)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data, self.dut)
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.dut["name"], self.base_dep_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data, self.dut)
        self.step.genInfo(ret)
        self.step.genInfo(self.base_dep_data2)
        validate = appliancePostBySp(RestURL.DEPLOYMENT_VALIDATE, self.base_dep_data2, self.sps[1])
        self.step.genInfo("%s" % validate)
        assert_true(not validate['err'])
        self.step.genInfo("Restoring deployment for {} with \n {}".format(self.sps[1]["name"], self.base_dep_data2))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.base_dep_data2, self.sps[1])
        self.step.genInfo(ret)
