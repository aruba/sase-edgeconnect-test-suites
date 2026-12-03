import lab_credentials
import pytest
import unittest

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp
import ipaddress
import threading


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.test_14_NAT_scale_16_interface_16_rule_inbound_snat_dnat_dpat_ha_local_and_partner_tunnel
]
class Test14NATScaleAutomation16Intf16RulesInboundSNATDNATDPATHALocalAndPartnerTunnel(SystemVxoaNATScaleTemp,TestCase):
    """
    NAT Inbound 16 interface 16 rules SNAT_dnat_DPAT HA Local/Partner Tunnel.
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
        self.no_of_sub_interfacs_to_config=24
        self.sub_intf_ip_start_a2 = self.drive_data['sub_intf_ip_start_a2'][0]
        self.configureSubInterfaceOnAppliance(interface_name=self.lanInterfaceName,
                                              sp=self.appliance_a2, num=self.no_of_sub_interfacs_to_config,
                                              vlanIdStart=self.vlanIdStart, ip_nw_starts_from=self.sub_intf_ip_start_a2)
        self.sp_names = [self.appliance_a1['name'],self.appliance_a2['name']]
        self.appliances=  [self.appliance_a1,self.appliance_a2]
        self.InterfaceNameAny = "any"



    def test_14_NAT_scale_16_interface_16_rule_inbound_snat_dnat_dpat_ha_local_and_partner_tunnel(self):
        self.step.genStep('NAT Scale Automation 16 int 16 rules inbound+snat+dnat+dpat HA Local/Partner tunnel')
        self.port_handle = self.create_device_on_spirent()
        self.step.genStep('create sub interface on ecv a2 similar to ecv a1 with .2 ip address')
        self.step.genStep('create VRRP seesion for 24 sub interface .1 as VRRP IP')
        self.createHAgroup(appliance1= self.sp_names[0], appliance2=self.sp_names[1], haint1="lan1",
                           haint2="lan1", hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=200, app1_lan_ha_ips=[],
                           app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[],
                           app2_wan_ha_nexthops=[],wan_bandwidth_app1=1000000, wan_bandwidth_app2=1000000)
        gw_addr_spirent = self.vrrp_gateway_address_for_spirent()
        self.config_vrrp_on_subinterfaces()
        # create HA
        # Remove and create new BIO apply it
        self.scale_out_branch_nat_rules(lanInterfaceName=self.InterfaceNameAny, vlanIdStart=self.vlanIdStart,
                                        count=self.count, sp=self.appliance_a1,
                                        direction=self.direction, TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.dest_network_address,
                                        translated_source_ntwk_address=self.dnat_network_address,
                                        translated_destination_ntwk_address=self.source_network_address,
                                        destination_ntwk_address=self.snat_network_address,no_of_interfacs=self.no_of_interfacs)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction=self.direction)
        self.scale_out_branch_nat_rules(lanInterfaceName=self.InterfaceNameAny, vlanIdStart=self.vlanIdStart,
                                        count=self.count, sp=self.appliance_a2,
                                        direction=self.direction, TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.dest_network_address,
                                        translated_source_ntwk_address=self.dnat_network_address,
                                        translated_destination_ntwk_address=self.source_network_address,
                                        destination_ntwk_address=self.snat_network_address,no_of_interfacs=self.no_of_interfacs)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a2, direction=self.direction)
        self.spirent_create_traffic(self.port_handle[1], self.dest_address,self.snat,
                                        self.dest_subinterface_ip_address,src_port=self.src_port_start,dst_port=self.dest_port_start)
        self.spirent_create_traffic(self.port_handle[0], self.source_address, self.dnat, gw_addr_spirent,
                                    src_port=self.dpat_port_start, dst_port=self.src_port_start)
        self.app_sess_a1.execute("subnet %s/16 nexthop %s interface %s" % (
        self.snat_network_address[0], self.source_address[0], self.lanInterfaceName + "." + str(self.vlanIdStart)))
        time.sleep(60)

        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle[::-1])
        time.sleep(160)
        self.verify_flow_details_with_threads(DNAT=True,SNAT=True,DPAT=True,direction=self.direction,HA=True,source_network_address=self.source_network_address,
                                         snat_network_address=self.snat_network_address,dnat_network_address=self.dnat_network_address,
                                         dest_network_address=self.dest_network_address,no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic(self.port_handle[::-1])
        self.spirent_verify_traffic_stats(self.port_handle[::-1])
        self.app_sess_a1.execute("no subnet %s/16 nexthop %s interface %s" % (self.snat_network_address[0],self.source_address[0], self.lanInterfaceName+"."+str(self.vlanIdStart)))
        self.resetFlows(spsessions=[self.app_sess_a1, self.app_sess_b])
        time.sleep(30)
        self.step.genStep("Swiching VRRP master to a2 by shutdown lan0 on a1 on verfiying nat")
        self.app_sess_a1.execute("interface %s shutdown" % self.lanInterfaceName)
        self.app_sess_a2.execute("subnet %s/16 nexthop %s interface %s" % (
            self.snat_network_address[0], self.source_address[0], self.lanInterfaceName + "." + str(self.vlanIdStart)))
        time.sleep(180)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle[::-1])
        time.sleep(60)
        self.verify_flow_details_with_threads(nepk=self.nepk_a2, DNAT=True, SNAT=True, DPAT=True, direction=self.direction,HA=True,
                                              source_network_address=self.source_network_address,
                                              snat_network_address=self.snat_network_address,
                                              dnat_network_address=self.dnat_network_address,
                                              dest_network_address=self.dest_network_address,
                                              no_of_interfacs=self.no_of_interfacs
                                              )
        self.spirent_stop_traffic(self.port_handle[::-1])
        self.spirent_verify_traffic_stats(self.port_handle[::-1])
        self.app_sess_a2.execute("no subnet %s/16 nexthop %s interface %s" % (
            self.snat_network_address[0], self.source_address[0], self.lanInterfaceName + "." + str(self.vlanIdStart)))

        time.sleep(30)
        self.step.genStep("Swiching VRRP master to a1 by no shutdown lan0 on a1 on verfiying nat")
        self.app_sess_a1.execute("no interface %s shutdown" % self.lanInterfaceName)
        self.app_sess_a1.execute("subnet %s/16 nexthop %s interface %s" % (
            self.snat_network_address[0], self.source_address[0], self.lanInterfaceName + "." + str(self.vlanIdStart)))
        time.sleep(180)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle[::-1])
        time.sleep(60)
        self.verify_flow_details_with_threads(DNAT=True, SNAT=True, DPAT=True, direction=self.direction, HA=True,
                                              source_network_address=self.source_network_address,
                                              snat_network_address=self.snat_network_address,
                                              dnat_network_address=self.dnat_network_address,
                                              dest_network_address=self.dest_network_address,
                                              no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic(self.port_handle[::-1])
        self.spirent_verify_traffic_stats(self.port_handle[::-1])



    def tearDown(self):
        try:
            self.config_2_nat_rule_for_cleanup(sp=self.appliance_a1)
            self.app_sess_a1.execute("no interface %s shutdown" % self.lanInterfaceName)
            self.app_sess_a1.execute("no subnet %s/16 nexthop %s interface %s" % (
                self.snat_network_address[0], self.source_address[0],
                self.lanInterfaceName + "." + str(self.vlanIdStart)))
            self.app_sess_a2.execute("no subnet %s/16 nexthop %s interface %s" % (
                self.snat_network_address[0], self.source_address[0],
                self.lanInterfaceName + "." + str(self.vlanIdStart)))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.config_2_nat_rule_for_cleanup(sp=self.appliance_a2)
            self.deleteHAgroup()
            # for sp, name in enumerate(self.sp_names):
            self.deleteVRRP(sp=0, sp_sess=self.app_sess_a1)
            self.deleteVRRP(sp=1, sp_sess=self.app_sess_a2)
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


