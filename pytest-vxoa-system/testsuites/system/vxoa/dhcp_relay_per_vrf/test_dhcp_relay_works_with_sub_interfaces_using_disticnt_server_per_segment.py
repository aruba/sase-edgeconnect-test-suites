import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
from randmac import RandMac
import copy
import re
import time

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_dhcp_relay_with_sub_interfaces_using_distinct_server_per_segment
]
class TestDhcpRelayWithSubInterfacesUsingDistinctServerPerSegment(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):

    """
    Verify DHCP relay with sub-interfaces using distinct server per segment option.

    author: sselvarajan
    """
    def init(self):
        """

        """
        self.dut = self.sps[0]
        self.relay_interface = ["lan0"]
        self.dhcpserverip = self.tgb_eth1
        self.dhcpserverip_2 = self.tgb2_eth1
        self.dep_info = {"lan0": self.dhcpserverip}
        self.vlan_start = 100
        self.redSeg_id = self.get_segment_id(segment=self.segments[0])
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.client_mac = []
        for i in range(0, 2):
            self.client_mac.append(str(RandMac("51:fa:00:00:00:00", True)))
        base_dep_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.base_dep_data = copy.deepcopy(base_dep_data)
        base_dep_data2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.base_dep_data2 = copy.deepcopy(base_dep_data2)

    def test_dhcp_relay_with_sub_interfaces_using_distinct_server_per_segment(self):
        """
        Test Steps:
        Create Sub interfaces in lan0: lan0.100 and configure dhcp relay.
        Setup DHCP server in default segment and non-default segment behind the appliance.
        Verify DHCP client receiving the IPs from the server for lan0 and the configured sub interfaces.
            -Verify DHCP relay configured in the appliance
            -Verify the flow data for bootp-dhcp app.
            -Verify the DHCP allocated IP address in DHCP client and server side.
        """
        self.spsessions[0].execute(" ip route %s /16 %s wan0 50 0.0.0.0" % (self.mg_subnet, self.wanem_to_sp0))
        self.configure_sub_interface(self.nepk_list[0], list(self.dep_info.keys())[0], self.sp0_lan0_ip, 1,
                                     self.vlan_start, relay=True, server=self.dhcpserverip_2)
        self.Update_vrf_deployment(self.sps[0], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan0", self.DefaultSeg_id)
        self.Update_vrf_deployment(self.sps[1], "lan1", self.redSeg_id)
        self.Update_sub_interface_vrf_deployment(self.sps[0], "lan0", [self.redSeg_id], ["100"])
        lan0_sub1 = self.getIntfIP(sess=self.spsessions[0], intf="lan0.100", cli_type='spcli')
        new_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.setupDHCPRelay(new_json_data, interface=self.dep_info, appliance=self.dut, per_segment=True)
        self.setupDHCPServer(sess=self.dhcp_servers[0]['tgsess'], ip_addr1=self.tga_eth1, router=self.sp0_lan0_ip)
        self.setupDHCPServer(sess=self.dhcp_servers[1]['tgsess'], ip_addr1=lan0_sub1, router=lan0_sub1)
        self.ConfigVlanOnTG(self.tg_ses[0], "eth1", 1, 100)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        self.step.genStep("Adding routes in TGs")
        self.dhcp_client['tgsess'].execute("ifconfig eth1.100 {}".format(str(re.sub("\.\d+$", ".20/24", lan0_sub1))))
        self.dhcp_client['tgsess'].execute("route add -net {} gw {}".format(str(re.sub("\.\d+$", ".0/24",
                                                                                      self.sp1_lan1_ip)), lan0_sub1))
        self.dhcp_servers[1]['tgsess'].execute("route add -net {} gw {}".format(str(re.sub("\.\d+$", ".0/24",
                                                                                           lan0_sub1)), self.sp1_lan1_ip))
        self.step.genStep("Verifying the dhcp requests for lan0 and its sub interface")

        client1 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac[0], interface="eth1",
                                              server_ip=self.dhcpserverip, relay_ip=self.sp0_lan0_ip)
        self.verifyFlow(self.sp0_lan0_ip, self.dhcpserverip, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')
        client2 = self.verify_dhcp_assignment(tg=self.dhcp_client, mac=self.client_mac[1], interface="eth1.100",
                                              server_ip=self.dhcpserverip_2, relay_ip=lan0_sub1)
        self.verifyFlow(lan0_sub1, self.dhcpserverip_2, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')
        self.step.genStep("Verify the offered IP in the configured DHCP servers")
        self.verifyDHCPStatusOnServer(self.dhcp_servers[0]['tgsess'], [self.client_mac[0], client1])
        self.verifyDHCPStatusOnServer(self.dhcp_servers[1]['tgsess'], [self.client_mac[1], client2])

    def tearDown(self):
        self.step.genStep("Testcase tearDown started")
        lan0_sub1 = self.getIntfIP(sess=self.spsessions[0], intf="lan0.100", cli_type='spcli')
        self.spsessions[0].execute(" no ip route %s /16" % (self.mg_subnet))
        self.dhcp_client['tgsess'].execute("route del -net {}".format(str(re.sub("\.\d+$", ".0/24", self.sp1_lan1_ip))))
        self.dhcp_servers[1]['tgsess'].execute("route del -net {}".format(str(re.sub("\.\d+$", ".0/24", lan0_sub1))))
        self.stopDHCPServer([self.dhcp_servers[0]["tgsess"], self.dhcp_servers[1]["tgsess"]])
        self.remove_vlan_in_tg(self.tg_ses[0], "eth1", 1, 100)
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
