import pytest
import unittest

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp
import ipaddress
import threading


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.test_NAT_scale_16_interface_16_rule_inbound_snat_dnat
]
class Test12NATScaleAutomation16Intf16RulesSNATDNATInbound(SystemVxoaNATScaleTemp,TestCase):
    """
    NAT Outbound 16 interface 16 rules SNAT Inbound
    Description:
    Supported Version: <redacted-ip>+
    author: Jkumar

     steps:
        1.Create 24 sub interface on both end appliance which are connected to Spirent.
        2.create overlay and appy it.
        3.Create NAT rules based on the test case
        4.Verify CLI for number of rules deployed in backend.
        5.Install required static route for routing streams.
        6.Create Raw steams and start the traffic.
        7.Verify some flows for interfaces on flow page for NAT info/Tx/Rx and other info.
        8.Stop traffic and Verify Spirent flow stats counter in both directions for number of frame sent/recived.
        9.Cleanup Spirent session.
        10.Resetflows and clear configs on appliances
    """

    def setUp(self):
        self.count = 16
        self.no_of_interfacs = 16
        self.init()
        self.direction = "inbound"
        self.InterfaceNameAny="any"
        self.tx_rx_action = "to_" + self.appliance_a1['name'] + "_Catchall"


    def test_12_NAT_scale_24_interface_256_rule_snat_dnat_inbound(self):
        self.step.genStep('NAT Scale Automation 24 int 256 rules inbound SNAT dnat')
        self.port_handle = self.create_device_on_spirent()
        # add static route for natted ip to get 2 way traffic
        self.scale_out_branch_nat_rules(lanInterfaceName=self.InterfaceNameAny, vlanIdStart=self.vlanIdStart, count=self.count, sp=self.appliance_b,
                                        direction=self.direction, TDPort=False, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.source_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.dest_network_address,
                                        destination_ntwk_address=self.dnat_network_address,no_of_interfacs=self.no_of_interfacs)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_b, direction=self.direction)
        self.app_sess_b.execute("subnet %s/16 nexthop %s interface %s" % (self.dnat_network_address[0],self.dest_address[0], self.lanInterfaceName+"."+str(self.vlanIdStart)))
        self.spirent_create_traffic(self.port_handle[0],self.source_address,self.dnat,self.subinterface_ip_address,
                                        src_port = "3000",dst_port="4000")
        self.spirent_create_traffic(self.port_handle[1], self.dest_address,self.snat,
                                        self.dest_subinterface_ip_address,src_port="4000",dst_port="3000")
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        time.sleep(30)
        self.verify_flow_details_with_threads(nepk=self.nepk_b,DNAT=True,SNAT=True,direction='inbound',source_network_address=self.source_network_address,
                                         snat_network_address=self.snat_network_address,dnat_network_address=self.dnat_network_address,
                                         dest_network_address=self.dest_network_address,no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.spirent_verify_traffic_stats(self.port_handle)
        self.app_sess_b.execute("no subnet %s/16 nexthop %s interface %s" % (self.dnat_network_address[0],self.dest_address[0], self.lanInterfaceName+"."+str(self.vlanIdStart)))
        self.spirent_remove_traffic_config()
        self.resetFlows(spsessions=[self.app_sess_a1, self.app_sess_b])


    def tearDown(self):
        try:
            self.config_2_nat_rule_for_cleanup(sp=self.appliance_b)
            self.app_sess_b.execute("no subnet %s/16 nexthop %s interface %s" % (
                self.dnat_network_address[0], self.dest_address[0],
                self.lanInterfaceName + "." + str(self.vlanIdStart)))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.cleanup()

    def create_device_on_spirent(self, spirent1=None, spirent2=None):
        if spirent1 is None:
            spirent1 = self.spirent1
        if spirent2 is None:
            spirent2 = self.spirent2
        port_handle = self.spirent_connect_reserve(spirent1, spirent2)

        self.spirent_create_device(port_handle[0],self.source_address,self.subinterface_ip_address)
        self.spirent_create_device(port_handle[1], self.dest_address, self.dest_subinterface_ip_address)
        return port_handle
