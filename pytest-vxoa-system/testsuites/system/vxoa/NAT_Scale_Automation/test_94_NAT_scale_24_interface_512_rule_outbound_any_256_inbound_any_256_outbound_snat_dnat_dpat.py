import lab_credentials
import pytest
import unittest

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp
import ipaddress
import threading


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.system_test_vxoa_NAT_scale_automation_512_cases,
    pytest.mark.test_94_NAT_scale_24_interface_512_rule_outbound_any_256_inbound_any_256_outbound_snat_dnat_dpat,
    pytest.mark.skip()
]
class Test94NATScaleAutomation24Intf512RulesOutboundSNATDNATDPAT256OutboundAny256InboundAny(SystemVxoaNATScaleTemp,TestCase):
    """
    NAT Outbound 24 interface 512 rules SNAT_dnat_DPAT with outbound / outbound any 256/Inbound any 256 rules
    Description:start traffic and verfiy flow and stats.
    Supported Version: <redacted-ip>+
    author: Jkumar
    Create 24x256 devices on Spirent and generate 2 flows for devices to get 12k flows to  match 12k nat rules.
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
        self.count = 256 #to create rules in 2 itreations to make it 512
        self.no_of_interfacs = 24
        self.init()
        self.direction = "outbound"
        # self.lanInterfaceName = "any"
        self.src_port_start_1 = 6000
        self.dest_port_start_1 = 7000
        self.dpat_port_start_1 = 8000
        self.priority = 7000



    def test_94_NAT_scale_24_interface_512_rule_outbound_any_256_inbound_any_256_outbound_snat_dnat_dpat(self):
        self.step.genStep('NAT Scale Automation 24 int 512 rules outbound any 256 inboumd any 256 outbound+snat+dnat+dpat')
        self.step.genStep("change config to support 512 rules on 24 intf")
        # self.app_sess_a1.execute("system brnat-rules-per-oif 512")
        # self.app_sess_a1.execute("wr mem")
        # self.app_sess_a1.execute("reboot")
        # time.sleep(360)
        # self.app_sess_a1.close()
        # for sp in self.sps:
        #     if "a1" in sp['name']:
        #         self.appliance_a1 = sp
        #         self.app_sess = ApMgmGlobals.getApplianceByIndex("a1")
        #         self.app_sess_a1 = ApplianceSession(sp)
        self.port_handle = self.create_device_on_spirent()
        self.scale_out_branch_nat_rules_for_512_rules(lanInterfaceName=self.lanInterfaceName, vlanIdStart=self.vlanIdStart,
                                        count=self.count, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.source_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.dest_network_address,
                                        destination_ntwk_address=self.dnat_network_address,
                                        no_of_interfacs=self.no_of_interfacs)
        time.sleep(600)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction=self.direction,
                                           no_of_nat_rules=2 * self.count * self.no_of_interfacs)
        self.app_sess_a1.execute("subnet %s/16" % self.snat_network_address[0])
        ###############################################
        #Adding another 256 rules on outbound any case
        ###############################################
        # new_ip_range = "<redacted-ip>"
        source_address_1,snat_1, dnat_1, dest_address_1 = [(lab_credentials.get('ip_1224'))],[(lab_credentials.get('ip_1671'))],[(lab_credentials.get('ip_1809'))],[(lab_credentials.get('ip_1290'))]
        source_network_address_1, snat_network_address_1, dnat_network_address_1, dest_network_address_1 = \
            [(lab_credentials.get('ip_1221'))],[(lab_credentials.get('ip_1670'))],[(lab_credentials.get('ip_1808'))],[(lab_credentials.get('ip_1288'))]
        self.scale_out_branch_nat_rules_update(lanInterfaceName="any", vlanIdStart=self.vlanIdStart,
                                        count=256, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=source_network_address_1,
                                        translated_source_ntwk_address=snat_network_address_1,
                                        translated_destination_ntwk_address=dest_network_address_1,
                                        destination_ntwk_address=dnat_network_address_1,
                                        no_of_interfacs=1,priority =17000)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction=self.direction,no_of_nat_rules=12288+256)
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
                                        no_of_interfacs=1, priority =18000)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction="inbound", no_of_nat_rules=256)
        self.app_sess_a1.execute("subnet %s/16" % self.dnat_network_address[0])
        self.app_sess_a1.execute("subnet %s/16 nexthop %s interface %s" % (
        self.dnat_network_address[0], self.source_address[0], self.lanInterfaceName + "." + str(self.vlanIdStart)))

        self.spirent_create_traffic(self.port_handle[0],self.source_address,self.dnat,self.subinterface_ip_address,
                                        src_port = self.src_port_start,dst_port=self.dest_port_start)
        self.spirent_create_traffic(self.port_handle[0], self.source_address, self.dnat, self.subinterface_ip_address,
                                    src_port=str(self.src_port_start_1), dst_port=str(self.dest_port_start_1))
        self.spirent_create_traffic(self.port_handle[1], self.dest_address,self.snat,
                                        self.dest_subinterface_ip_address,src_port=self.dpat_port_start,
                                    dst_port=self.src_port_start)
        self.spirent_create_traffic(self.port_handle[1], self.dest_address, self.snat,
                                    self.dest_subinterface_ip_address, src_port=str(self.dpat_port_start_1),
                                    dst_port=str(self.src_port_start_1))

        self.spirent_create_traffic(self.port_handle[0],source_address_1,dnat_1,self.subinterface_ip_address,
                                        src_port = self.src_port_start,dst_port=self.dest_port_start,no_of_interfacs=1,
                                    count=256)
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
        stream2=self.spirent_create_traffic(self.port_handle[0], self.source_address, self.snat, self.subinterface_ip_address,
                                    src_port=self.dpat_port_start, dst_port=self.src_port_start,no_of_interfacs=1,
                                    count=256,stream=True)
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
                                              no_of_interfacs=1,count=256)

        self.verify_flow_details_with_threads(DNAT=True, SNAT=True, DPAT=True, direction='inbound',
                                              source_network_address=self.dest_network_address,
                                              snat_network_address=self.snat_network_address,
                                              dnat_network_address=self.dnat_network_address,
                                              dest_network_address=self.source_network_address,
                                              no_of_interfacs=1,count=256)
        self.verify_flow_details_with_threads(DNAT=True,SNAT=True,DPAT=True,direction='outbound',
                                              source_network_address=self.source_network_address,
                                              snat_network_address=self.snat_network_address,
                                              dnat_network_address=self.dnat_network_address,
                                              dest_network_address=self.dest_network_address,
                                              no_of_interfacs=self.no_of_interfacs)
        self.dest_port = self.dest_port_start_1
        self.dpat_port = self.dpat_port_start_1
        self.verify_flow_details_with_threads(DNAT=True, SNAT=True, DPAT=True, direction='outbound',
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
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address_1[0])
            self.app_sess_a1.execute("no subnet %s/16" % self.dnat_network_address[0])
            self.app_sess_a1.execute("no subnet %s/16 nexthop %s interface %s" % (
                self.dnat_network_address[0], self.source_address[0],
                self.lanInterfaceName + "." + str(self.vlanIdStart)))
            self.app_sess_a1.execute("system brnat-rules-per-oif 256")

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            # self.config_2_nat_rule_for_cleanup(sp=self.appliance_a1)
            self.cleanup()

