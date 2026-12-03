import lab_credentials
import pytest
import unittest

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp
import ipaddress
import threading


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.test_24_NAT_scale_64_interface_96_rule_outbound_any_256_inbound_any_256_outbound_snat_dnat_dpat
]
class Test24NATScaleAutomation64Intf96RulesOutboundSNATDNATDPAT(SystemVxoaNATScaleTemp,TestCase):
    """
    NAT Outbound 64 interface 96 rules SNAT_dnat_DPAT with outbound / outbound any 256/Inbound any 256 rules
    Description:start traffic and verfiy flow and stats.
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
        self.count = 96
        self.no_of_interfacs = 64
        self.init()
        self.direction = "outbound"
        self.sub_intf_ip_start_a1 = self.drive_data['sub_intf_ip_start_a1'][0]
        self.sub_intf_ip_start_b = self.drive_data['sub_intf_ip_start_b'][0]
        self.json_data_a1 = applianceGetBySp(RestURL.DEPLOYMENT, self.appliance_a1)
        self.json_data_b = applianceGetBySp(RestURL.DEPLOYMENT, self.appliance_b)
        self.configureSubInterfaceOnAppliance(interface_name=self.lanInterfaceName,
                                              sp=self.appliance_a1, num=self.no_of_interfacs,
                                              vlanIdStart=self.vlanIdStart, ip_nw_starts_from=self.sub_intf_ip_start_a1)
        self.configureSubInterfaceOnAppliance(interface_name=self.lanInterfaceName,
                                              sp=self.appliance_b, num=self.no_of_interfacs,
                                              vlanIdStart=self.vlanIdStart,
                                              ip_nw_starts_from=self.sub_intf_ip_start_b)
        self.subinterface_ip_address = self.get_subinterface_ip_address(self.lanInterfaceName, self.appliance_a1)
        self.source_address, self.snat, self.dnat, self.dest_address = self.get_interface_address_for_spirent(
            self.subinterface_ip_address)
        self.dest_subinterface_ip_address = self.get_subinterface_ip_address(self.lanInterfaceName, self.appliance_b)
        self.source_network_address, self.snat_network_address, self.dnat_network_address, self.dest_network_address = \
            self.get_network_address_for_flow_verfication(
                self.subinterface_ip_address)



    def test_24_NAT_scale_64_interface_96_rule_outbound_any_256_inbound_any_256_outbound_snat_dnat_dpat(self):
        self.step.genStep('NAT Scale Automation 64 int 96 outbound any 256 inboumd any 256 rules outbound+snat+dnat+dpat')
        self.step.genStep("change config to support 96 rules on 64 intf")
        self.app_sess_a1.execute("system brnat-rules-per-oif 96")
        self.app_sess_a1.execute("system brnat-outif-number 64")
        self.port_handle = self.create_device_on_spirent()
        self.scale_out_branch_nat_rules(lanInterfaceName=self.lanInterfaceName, vlanIdStart=self.vlanIdStart,
                                        count=self.count, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.source_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.dest_network_address,
                                        destination_ntwk_address=self.dnat_network_address,
                                        no_of_interfacs=self.no_of_interfacs)
        time.sleep(60)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction=self.direction)
        self.app_sess_a1.execute("subnet %s/16" % self.snat_network_address[0])
        ###############################################
        #Adding another 256 rules on outbound any case
        ###############################################
        # new_ip_range = "<redacted-ip>"
        source_address_1,snat_1, dnat_1, dest_address_1 = [(lab_credentials.get('ip_1224'))],[(lab_credentials.get('ip_1671'))],[(lab_credentials.get('ip_1809'))],[(lab_credentials.get('ip_1290'))]
        source_network_address_1, snat_network_address_1, dnat_network_address_1, dest_network_address_1 =\
            [(lab_credentials.get('ip_1221'))],[(lab_credentials.get('ip_1670'))],[(lab_credentials.get('ip_1808'))],[(lab_credentials.get('ip_1288'))]
        self.scale_out_branch_nat_rules_update(lanInterfaceName="any", vlanIdStart=self.vlanIdStart,
                                        count=256, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=source_network_address_1,
                                        translated_source_ntwk_address=snat_network_address_1,
                                        translated_destination_ntwk_address=dest_network_address_1,
                                        destination_ntwk_address=dnat_network_address_1,
                                        no_of_interfacs=1,priority = 7000)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction=self.direction,no_of_nat_rules=6400)
        self.app_sess_a1.execute("subnet %s/16" % snat_network_address_1[0])
        self.snat_network_address_1 = snat_network_address_1
        ###############################################
        # Adding another 256 rules on inbound any case
        ###############################################
        self.scale_out_branch_nat_rules_update(lanInterfaceName="any", vlanIdStart=self.vlanIdStart,
                                        count=256, sp=self.appliance_a1,
                                        direction="inbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.dest_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.source_network_address,
                                        destination_ntwk_address=self.dnat_network_address,
                                        no_of_interfacs=1, priority = 8000)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction="inbound", no_of_nat_rules=256)
        self.app_sess_a1.execute("subnet %s/16" % self.dnat_network_address[0])
        self.app_sess_a1.execute("subnet %s/16 nexthop %s interface %s" % (
        self.dnat_network_address[0], self.source_address[0], self.lanInterfaceName + "." + str(self.vlanIdStart)))

        self.spirent_create_traffic(self.port_handle[0],self.source_address,self.dnat,self.subinterface_ip_address,
                                        src_port = self.src_port_start,dst_port=self.dest_port_start,
                                        no_of_interfacs=self.no_of_interfacs,count=self.count)
        self.spirent_create_traffic(self.port_handle[1], self.dest_address,self.snat,
                                        self.dest_subinterface_ip_address,src_port=self.dpat_port_start,
                                        dst_port=self.src_port_start,no_of_interfacs=self.no_of_interfacs,count=self.count)
        self.spirent_create_traffic(self.port_handle[0],source_address_1,dnat_1,self.subinterface_ip_address,
                                        src_port = self.src_port_start,dst_port=self.dest_port_start,
                                        no_of_interfacs=1,count=256)
        self.spirent_create_traffic(self.port_handle[1], dest_address_1,snat_1,
                                        self.dest_subinterface_ip_address,src_port=self.dpat_port_start,
                                        dst_port=self.src_port_start,no_of_interfacs=1,count=256)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        ##  3 ##
        time.sleep(10)
        stream1=self.spirent_create_traffic(self.port_handle[1], self.dest_address, self.dnat,
                                    self.dest_subinterface_ip_address, src_port=self.src_port_start,
                                    dst_port=self.dest_port_start,no_of_interfacs=1,count=256,stream=True)
        stream2=self.spirent_create_traffic(self.port_handle[0], self.source_address, self.snat,
                                            self.subinterface_ip_address,src_port=self.dpat_port_start,
                                            dst_port=self.src_port_start,no_of_interfacs=1, count=256,stream=True)
        self.spirent_start_stream_traffic(stream1)
        time.sleep(5)
        self.spirent_start_stream_traffic(stream2)
        time.sleep(160)
        #stream_handle
        self.verify_flow_details_with_threads(DNAT=True, SNAT=True, DPAT=True, direction='outbound',
                                              source_network_address=source_network_address_1,
                                              snat_network_address=snat_network_address_1,
                                              dnat_network_address=dnat_network_address_1,
                                              dest_network_address=dest_network_address_1,
                                              no_of_interfacs=1)

        self.verify_flow_details_with_threads(DNAT=True, SNAT=True, DPAT=True, direction='inbound',
                                              source_network_address=self.dest_network_address,
                                              snat_network_address=self.snat_network_address,
                                              dnat_network_address=self.dnat_network_address,
                                              dest_network_address=self.source_network_address,
                                              no_of_interfacs=1)
        self.verify_flow_details_with_threads(DNAT=True,SNAT=True,DPAT=True,direction='outbound',
                                              source_network_address=self.source_network_address,
                                              snat_network_address=self.snat_network_address,
                                              dnat_network_address=self.dnat_network_address,
                                              dest_network_address=self.dest_network_address,
                                              no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.spirent_verify_traffic_stats(self.port_handle)
        self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])

    def tearDown(self):
        try:
            self.app_sess_a1.execute("system brnat-outif-number 24")
            self.app_sess_a1.execute("system brnat-rules-per-oif 256")
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address_1[0])
            self.app_sess_a1.execute("no subnet %s/16" % self.dnat_network_address[0])
            self.app_sess_a1.execute("no subnet %s/16 nexthop %s interface %s" % (
                self.dnat_network_address[0], self.source_address[0],
                self.lanInterfaceName + "." + str(self.vlanIdStart)))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            appliancePostBySp(RestURL.DEPLOYMENT, self.json_data_a1, self.appliance_a1)
            appliancePostBySp(RestURL.DEPLOYMENT, self.json_data_b, self.appliance_b)
            self.config_2_nat_rule_for_cleanup(sp=self.appliance_a1)
            self.cleanup()

