import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
import copy
from randmac import RandMac
import threading

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_dhcp_relay_global_all_lan_interfaces_options
]
class TestDhcpRelayGlobalAllLanInterfacesOptions(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    1) Verify dhcp relay options common|Distinct works global.
    2) Verify dhcp relay in "default" with common dhcp server config,
       and two non-default segments with distinct server config for at least 50 users per segment

    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dut = self.sps[0]
        self.relay_interface = ["lan0", "lan1"]
        self.dhcpserverip = self.tgb_eth1
        self.dhcpserverip_2 = self.tgb2_eth1
        self.dep_info = {"lan0": self.dhcpserverip}
        self.dep_info_2 = {"lan1": self.dhcpserverip_2}
        self.redSeg_id = self.get_segment_id(segment=self.segments[0])
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)
        self.spsessions[0].execute(" ip route %s /16 %s wan0 50 0.0.0.0" % (self.mg_subnet, self.wanem_to_sp0))
        base_dep_data2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.base_dep_data2 = copy.deepcopy(base_dep_data2)

    def test_dhcp_relay_global_all_lan_interfaces_options(self):
        """
        Test Steps:
        Create non-default segment and assign to lan1 interface.
        Assign default segment and assign to lan0 interface.
        Setup DHCP server in both default and non-default segments behind the appliance on the other end.
        Configure DHCP relay for the default segment (lan0) via appliance deployment and
         select "Common DHCP server for all segment" option.
        Configure DHCP relay for the non-default segment (lan1) via appliance deployment and
         select "Distinct DHCP server per segment" option.
        Verify global option is set to "Distinct DHCP server per Segment".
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
        self.step.genStep("Configure and verify DHCP relay with common server for all segment option for "
                          "default segment in {}".format(self.dut["name"]))
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.setupDHCPRelay(json_data, interface=self.dep_info,
                            appliance=self.dut)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        self.step.genStep("Configure and verify DHCP relay with distinct server per segment option for "
                          "non-default segment in {}".format(self.dut["name"]))
        new_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.setupDHCPRelay(new_json_data, interface=self.dep_info_2,
                            appliance=self.dut, per_segment=True)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        self.step.genStep("Get the deployment info and verify serverPerSegment is set True in {}"
                          .format(self.dut["name"]))
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        assert_true(dep_data["sysConfig"]["serverPerSegment"] is True)
        default_seg_mac = []
        for i in range(50):
            default_seg_mac.append(RandMac("aa:00:00:00:00:00", True))
        non_default_seg_mac = []
        for j in range(50):
            non_default_seg_mac.append(RandMac("ab:00:00:00:00:00", True))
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
        self.step.genStep("Testcase test_dhcp_relay_global_all_lan_interfaces_options tearDown")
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
