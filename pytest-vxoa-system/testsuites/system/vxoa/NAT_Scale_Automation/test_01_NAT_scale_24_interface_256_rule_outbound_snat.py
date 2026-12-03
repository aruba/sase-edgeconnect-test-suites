import pytest
import unittest

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp
import ipaddress
import threading

pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.test_01_NAT_scale_24_interface_256_rule_outbound_snat
]
class Test01NATScaleAutomation24Intf256RulesOutboundSNAT(SystemVxoaNATScaleTemp,TestCase):
    """
    NAT Outbound 24 interface 256 rules SNAT
    Description:NAT Outbound 24 interface 256 rules SNAT and verfiy some flows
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
        self.count = 256
        self.no_of_interfacs = 24
        self.init()
        self.direction = "outbound"

    def test_01_NAT_scale_24_interface_256_rule_outbound_snat(self):
        self.step.genStep('NAT Scale Automation 24_interface_256_rule_outbound_snat')
        self.port_handle = self.create_device_on_spirent()
        self.scale_out_branch_nat_rules(lanInterfaceName=self.lanInterfaceName, vlanIdStart=self.vlanIdStart,
                                        count=self.count, sp=self.appliance_a1,
                                        direction="outbound", TDPort=False, SNAT=True, DNAT=False,
                                        source_ntwk_address=self.source_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.dnat_network_address,
                                        destination_ntwk_address=self.dest_network_address,
                                        no_of_interfacs=self.no_of_interfacs,dest_port=None,translated_dest_port=None,
                                        priority=10)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction=self.direction)
        self.app_sess_a1.execute("subnet %s/16" % self.snat_network_address[0])
        self.spirent_create_traffic(self.port_handle[0],self.source_address,self.dest_address,
                                    self.subinterface_ip_address,
                                    src_port=self.src_port_start,dst_port=self.dest_port_start)
        self.spirent_create_traffic(self.port_handle[1], self.dest_address,self.snat,
                                    self.dest_subinterface_ip_address,src_port=self.dest_port_start,
                                    dst_port=self.src_port_start)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        time.sleep(30)
        self.verify_flow_details_with_threads(SNAT=True,direction='outbound',
                                              source_network_address=self.source_network_address,
                                                snat_network_address=self.snat_network_address,
                                              dnat_network_address=self.dnat_network_address,
                                                dest_network_address=self.dest_network_address,
                                              no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.spirent_verify_traffic_stats(self.port_handle)


    def tearDown(self):
        try:
            # self.config_2_nat_rule_for_cleanup(sp=self.appliance_a1)
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.cleanup()



