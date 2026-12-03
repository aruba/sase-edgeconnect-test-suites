import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp
from randmac import RandMac

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_dhcp_relay_zz_verify_packets_for_source_and_destination_are_using_port_67_yoctoos_726_te_1262
]
class TestDhcpRelayVerifyPacketsForSourceAndDestinationUsingPort67(SystemVxoaDhcpRelayPerVrfTemp, DhcpHelpers, TestCase):
    """
    VXOA-74469(test_dhcp_relay_zz_verify_packets_for_source_and_destination_are_using_port_67_yoctoos_726_te_1262)
        Steps:
            1. Configure DHCP Server on the Wanem
            2. Configure DHCP Relay on appliance ecva
            3. Try to get the ip address for the tga
            4. Verify that the flow is using port no 67 for source and destination and tunnel used is passthrough
            5. Verify that tga is getting assigned with ip address

        author: Vikas
        Category/group:DHCP
        CFD: TE-1262 & YOCTOOS-726
        Supported version: 9.3.0+

        WANEM DHCP Server .conf file

        ddns-update-style interim;
        ignore client-updates;
        subnet <redacted-ip> netmask 255.255.255.0 {
        range <redacted-ip> <redacted-ip>;
        option subnet-mask 255.255.255.0;
        option broadcast-address <redacted-ip>;
        option routers 1;
        option domain-name-servers <redacted-ip>;
        option ntp-servers <redacted-ip>;
        default-lease-time 300;
        max-lease-time 300;
        }
        subnet <redacted-ip> netmask 255.255.255.0 {
        }

    """
    def init(self):
        self.dut = self.sps[0]
        self.port_number='67'
        self.application='Bootp-dhcp'


    def test_dhcp_relay_zz_verify_packets_for_source_and_destination_are_using_port_67_yoctoos_726_te_1262(self):
        self.step.genInfo("Saving Deployment data before adding a new interface For TearDown Use")
        self.deployment_data_ecva = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])

        self.step.genStep("Configure DHCP Server on the wanem")
        self.setupDHCPServer(sess=self.wanem_sess, ip_addr1=self.tga_eth1, router=self.sp0_wan0_ip)
        time.sleep(40)

        self.step.genStep("Configure DHCP Relay on the ecva")
        self.step.genStep("Configure and verify DHCP relay with common server for all segment option for "
                          "default segment in {}".format(self.dut["name"]))
        self.json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.dut)
        self.setupDHCPRelay(self.json_data, interface={"lan0": self.wanem_to_sp0},
                            appliance=self.dut)
        self.verifyDHCPRelayConfigInAppliance(self.spsessions[0])
        time.sleep(20)
        self.step.genStep("verify the flow and see it is using port 67 or not")
        default_seg_mac = []
        for i in range(5):
            default_seg_mac.append(RandMac("aa:00:00:00:00:00", True))
        self.dhcp_verificiations(default_seg_mac,'eth1',self.wanem_to_sp0,self.sp0_lan0_ip)
        #self.verifyFlow(src_ip=self.sp0_lan0_ip, dst_ip=self.wanem_to_sp0, port1=self.port_number, port2=self.port_number, sp=self.dut, appExp=self.application)

    def tearDown(self):
        self.step.genStep("Stopping the configured DHCP Server")
        self.wanem_sess.execute('service dhcpd stop')
        appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_data_ecva, self.sps[0])

    def dhcp_verificiations(self, client_mac, interface, server, relay):
        """
            -Initiate dhtest from the client and verify the dhtest response and flow in appliance.
        """
        for mac in client_mac:
            self.verify_dhcp_assignment(tg=self.dhcp_client, mac=mac, interface=interface,
                                        server_ip=server, relay_ip=relay)
            self.verifyFlow(relay, server, port1=67, port2=67, sp=self.dut, appExp='Bootp-dhcp')