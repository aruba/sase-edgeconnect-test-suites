import lab_credentials
import pytest
import unittest

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.test_09_NAT_scale_24_interface_256_rule_outbound_snat_dnat_dpat_ha_local_tunnel
]
class Test04NATScaleAutomation24Intf256RulesOutboundSNATDNATDPATHALocalTunnel(SystemVxoaNATScaleTemp,TestCase):
    """
    NAT Outbound 24 interface 256 rules SNAT_dnat_DPAT HA Local Tunnel.
    Description:
    Supported Version: <redacted-ip>+
    author: Jkumar

     steps:
        1.Create 24 sub interface on both end appliance which are connected to Spirent.
        2.create overlay and appy it.
        3.Create HA with VRRP NAT rules based on the test case
        4.Verify CLI for number of rules deployed in backend.
        5.Install required static route for routing streams.
        6.Create Raw steams and start the traffic.
        7.Verify some flows for interfaces on flow page for NAT info/Tx/Rx and other info.
        8.Stop traffic and Verify Spirent flow stats counter in both directions for number of frame sent/recived.
        9.Cleanup Spirent session.
        10.Resetflows and clear HA with VRRP configs on appliances
    """

    def setUp(self):
        self.count = 256
        self.no_of_interfacs = 24
        self.init()
        self.direction = "outbound"
        self.no_of_sub_interfacs_to_config=24
        self.sub_intf_ip_start_a2 = self.drive_data['sub_intf_ip_start_a2'][0]
        self.configureSubInterfaceOnAppliance(interface_name=self.lanInterfaceName,
                                              sp=self.appliance_a2, num=self.no_of_sub_interfacs_to_config,
                                              vlanIdStart=self.vlanIdStart, ip_nw_starts_from=self.sub_intf_ip_start_a2)
        self.sp_names = [self.appliance_a1['name'],self.appliance_a2['name']]
        self.appliances=  [self.appliance_a1,self.appliance_a2]

    def test_09_NAT_scale_24_interface_256_rule_outbound_snat_dnat_dpat_ha_local_tunnel(self):
        self.step.genStep('NAT Scale Automation 24 int 256 rules outbound+snat+dnat+dpat HA/VRRP')
        self.port_handle = self.create_device_on_spirent()
        #create sub interface on ecv a2 similar to ecv a1 with .2 ip address
        #create VRRP seesion for 24 sub interface .1 as VRRP IP
        self.createHAgroup(appliance1= self.sp_names[0], appliance2=self.sp_names[1], haint1="lan1",
                           haint2="lan1", hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=200, app1_lan_ha_ips=[],
                           app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[],
                           app2_wan_ha_nexthops=[],wan_bandwidth_app1=1000000, wan_bandwidth_app2=1000000)
        gw_addr_spirent = self.vrrp_gateway_address_for_spirent()
        self.config_vrrp_on_subinterfaces()
        # create HA
        # Remove and create new BIO apply it
        self.scale_out_branch_nat_rules(lanInterfaceName=self.lanInterfaceName, vlanIdStart=self.vlanIdStart, count=self.count, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.source_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.dest_network_address,
                                        destination_ntwk_address=self.dnat_network_address,no_of_interfacs=self.no_of_interfacs)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction=self.direction)
        self.scale_out_branch_nat_rules(lanInterfaceName=self.lanInterfaceName, vlanIdStart=self.vlanIdStart,
                                        count=self.count, sp=self.appliance_a2,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.source_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.dest_network_address,
                                        destination_ntwk_address=self.dnat_network_address,no_of_interfacs=self.no_of_interfacs)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a2, direction=self.direction)
        self.app_sess_a1.execute("subnet %s/16" % self.snat_network_address[0])
        self.spirent_create_traffic(self.port_handle[0],self.source_address,self.dnat,gw_addr_spirent,
                                        src_port = self.src_port_start,dst_port=self.dest_port_start)
        self.spirent_create_traffic(self.port_handle[1], self.dest_address,self.snat,
                                        self.dest_subinterface_ip_address,src_port=self.dpat_port_start,dst_port=self.src_port_start)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        time.sleep(60)
        self.verify_flow_details_with_threads(DNAT=True,SNAT=True,DPAT=True,direction='outbound',source_network_address=self.source_network_address,
                                         snat_network_address=self.snat_network_address,dnat_network_address=self.dnat_network_address,
                                         dest_network_address=self.dest_network_address,no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.spirent_verify_traffic_stats(self.port_handle)
        self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
        # self.spirent_remove_traffic_config()
        self.resetFlows(spsessions=[self.app_sess_a1, self.app_sess_b])
        self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
        self.step.genStep("Swiching VRRP master to a2 by shutdown lan0 on a1 on verfiying nat")
        self.app_sess_a1.execute("interface %s shutdown" % self.lanInterfaceName)
        time.sleep(180)
        self.app_sess_a2.execute("subnet %s/16" % self.snat_network_address[0])
        time.sleep(60)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        time.sleep(60)
        self.verify_flow_details_with_threads(nepk=self.nepk_a2, DNAT=True, SNAT=True, DPAT=True, direction='outbound',source_network_address=self.source_network_address,
                                         snat_network_address=self.snat_network_address,dnat_network_address=self.dnat_network_address,
                                         dest_network_address=self.dest_network_address,no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.spirent_verify_traffic_stats(self.port_handle)
        self.app_sess_a2.execute("no subnet %s/16" % self.snat_network_address[0])
        ##############################################################################
        self.step.genStep("Swiching VRRP master to a1 by no shutdown lan0 on a1 on verfiying nat")
        self.app_sess_a1.execute("no interface %s shutdown" % self.lanInterfaceName)
        self.app_sess_a1.execute("subnet %s/16" % self.snat_network_address[0])
        time.sleep(180)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        time.sleep(160)
        self.verify_flow_details_with_threads(DNAT=True, SNAT=True, DPAT=True, direction='outbound',
                                              source_network_address=self.source_network_address,
                                              snat_network_address=self.snat_network_address,
                                              dnat_network_address=self.dnat_network_address,
                                              dest_network_address=self.dest_network_address,
                                              no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.spirent_verify_traffic_stats(self.port_handle)
        # self.spirent_remove_traffic_config()
        self.resetFlows(spsessions=[self.app_sess_a2, self.app_sess_b])

    def tearDown(self):
        try:
            self.app_sess_a1.execute("no interface %s shutdown" % self.lanInterfaceName)
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
            self.app_sess_a2.execute("no subnet %s/16" % self.snat_network_address[0])
            self.config_2_nat_rule_for_cleanup(sp=self.appliance_a1)
            self.config_2_nat_rule_for_cleanup(sp=self.appliance_a2)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.deleteHAgroup()
            # for sp, name in enumerate(self.sp_names):
            self.deleteVRRP(sp=0, sp_sess=self.app_sess_a1)
            self.deleteVRRP(sp=1, sp_sess=self.app_sess_a2)
            self.cleanup()


