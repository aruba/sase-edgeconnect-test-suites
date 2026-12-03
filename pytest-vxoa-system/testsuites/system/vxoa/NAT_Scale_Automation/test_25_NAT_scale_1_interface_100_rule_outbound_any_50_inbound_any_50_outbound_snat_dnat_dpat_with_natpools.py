import lab_credentials
import pytest
import unittest

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp
import ipaddress
import threading


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation
]
class Test25NATScaleAutomation1Intf100Rules5OutboundAny50Inbound50OutboundSNATDNATDPATWithNATpools(SystemVxoaNATScaleTemp,TestCase):
    """
    NAT Outbound 5 interface 10 rules SNAT_dnat_DPAT with outbound / outbound any 50/Inbound any 50 rules
    Description:start traffic and verfiy flow and stats.
    Supported Version: <redacted-ip>+
    author: Jkumar

    Note: first will create the all the brnat rules and then nat pools are updated on the existing rules.
          lan0.100 - 100 rules
          outbound any - 50 rules
          inbound any - 50 rules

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
        self.count_1 = 50

    # def get_nat_maps(self,sp=None):
    #     out = applianceGetBySp(RestURL.NAT_POOL_POST, sp)
    #     return out.keys()


    def test_25_NAT_scale_1_interface_100_rule_outbound_any_50_inbound_any_50_outbound_snat_dnat_dpat_with_natpools(self):
        self.step.genStep('NAT Outbound 10 interface 10 rules SNAT_dnat_DPAT with outbound outbound any 50 inbound any 50 rules')
        self.port_handle = self.create_device_on_spirent()
        self.scale_out_branch_nat_rules(lanInterfaceName=self.lanInterfaceName, vlanIdStart=self.vlanIdStart,
                                        count=self.count, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.source_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.dest_network_address,
                                        destination_ntwk_address=self.dnat_network_address,
                                        no_of_interfacs=self.no_of_interfacs)
        self.create_nat_pools(no_of_interfaces=1,ntwk_address=self.snat_network_address,
                             start=0,end=100,direction=self.direction,sp=self.appliance_a1)
        nat_pools = [str(x) for x in range(0,100)]
        self.scale_out_branch_nat_rules_update_with_nat_pools(lanInterfaceName=self.lanInterfaceName, vlanIdStart=self.vlanIdStart,
                                        count=100, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.source_network_address,
                                        nat_pools=nat_pools,
                                        translated_destination_ntwk_address=self.dest_network_address,
                                        destination_ntwk_address=self.dnat_network_address,
                                        no_of_interfacs=1,priority = 10)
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
                                               no_of_interfacs=1, priority=7000)
        self.create_nat_pools(no_of_interfaces=1, ntwk_address=snat_network_address_1,
                             start=100, end=150, direction=self.direction, sp=self.appliance_a1)
        nat_pools_1=[str(x) for x in range(100,150)]
        self.scale_out_branch_nat_rules_update_with_nat_pools(lanInterfaceName="any", vlanIdStart=self.vlanIdStart,
                                        count=self.count_1, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=source_network_address_1,
                                        nat_pools=nat_pools_1,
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
                                               no_of_interfacs=1, priority=8000)
        self.create_nat_pools(no_of_interfaces=1, ntwk_address=self.snat_network_address,
                             start=150, end=200, direction="inbound", sp=self.appliance_a1)
        nat_pools_2 = [str(x) for x in range(150,200)]
        self.scale_out_branch_nat_rules_update_with_nat_pools(lanInterfaceName="any", vlanIdStart=self.vlanIdStart,
                                        count=self.count_1, sp=self.appliance_a1,
                                        direction="inbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.dest_network_address,
                                        nat_pools=nat_pools_2,
                                        translated_destination_ntwk_address=self.source_network_address,
                                        destination_ntwk_address=self.dnat_network_address,
                                        no_of_interfacs=1, priority = 8000)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction="inbound", no_of_nat_rules=self.count)
        self.app_sess_a1.execute("subnet %s/16" % self.dnat_network_address[0])
        self.app_sess_a1.execute("subnet %s/16 nexthop %s interface %s" % (
        self.dnat_network_address[0], self.source_address[0], self.lanInterfaceName + "." + str(self.vlanIdStart)))

        self.spirent_create_traffic(self.port_handle[0],self.source_address,self.dnat,self.subinterface_ip_address,
                                        src_port = self.src_port_start,dst_port=self.dest_port_start)
        self.spirent_create_traffic(self.port_handle[1], self.dest_address,self.snat,
                                        self.dest_subinterface_ip_address,src_port=self.dpat_port_start,
                                        dst_port=self.src_port_start)
        self.spirent_create_traffic(self.port_handle[0],source_address_1,dnat_1,self.subinterface_ip_address,
                                        src_port = self.src_port_start,dst_port=self.dest_port_start,
                                        no_of_interfacs=1,count=self.count)
        self.spirent_create_traffic(self.port_handle[1], dest_address_1,snat_1,
                                        self.dest_subinterface_ip_address,src_port=self.dpat_port_start,
                                        dst_port=self.src_port_start,no_of_interfacs=1,count=self.count)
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
                                              no_of_interfacs=1,dest_port=self.dest_port)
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
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address_1[0])
            self.app_sess_a1.execute("no subnet %s/16" % self.dnat_network_address[0])
            self.app_sess_a1.execute("no subnet %s/16 nexthop %s interface %s" % (
                self.dnat_network_address[0], self.source_address[0],
                self.lanInterfaceName + "." + str(self.vlanIdStart)))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
            self.config_2_nat_rule_for_cleanup(sp=self.appliance_a1)
            appliancePostBySp(RestURL.NAT_POOL_POST, {}, self.appliance_a1)
            self.cleanup()

    def create_nat_pools(self,no_of_interfaces=None,ntwk_address=None,start=None,end=None,direction=None,sp=None):
        pool = {}
        for i in range(no_of_interfaces):
            subnet = ntwk_address[i]
            self.step.genStep("create NAT pools with subnet:%s" % subnet)
            translated_source_address = list(ipaddress.ip_network(subnet+'/22').hosts())[3:]
            id = i* no_of_interfaces +start
            for i in range(0,end-start):
                pool[str(id)] = {
                    "comment": "automation",
                    "dir": direction,
                    "name": "nat_pool_"+str(id),
                    "pat": 1,
                    "subnet": str(translated_source_address[i])+"/32"
                }
                id += 1
        out = applianceGetBySp(RestURL.NAT_POOL_POST, sp)
        out.update(pool)
        appliancePostBySp(RestURL.NAT_POOL_POST, out, sp)
        time.sleep(60)

    def scale_out_branch_nat_rules_update_with_nat_pools(self,lanInterfaceName=None,vlanIdStart=None,count=None,sp=None,
                                   direction=None,TDPort=False,SNAT=False,DNAT=False,
                                   source_ntwk_address=None,nat_pools=None,
                                   translated_destination_ntwk_address=None,destination_ntwk_address=None,
                                   no_of_interfacs=None,priority =None):
        dest_port  = self.dest_port
        translated_dest_port = self.dpat_port
        # priority = 7000
        prio = {}
        for j in range(no_of_interfacs):
            source_ntwk_addres = source_ntwk_address[j]
            # translated_source_ntwk_addres = translated_source_ntwk_address[i]
            translated_destination_ntwk_addres = translated_destination_ntwk_address[j]
            destination_ntwk_addres = destination_ntwk_address[j]
            self.step.genStep("create NAT rules with source_address:%s, destination_address:%s  translated_source_address:nat_pools, "
                              "translated_destination_address:%s TDPort:%s" % (source_ntwk_addres,destination_ntwk_addres,
                            translated_destination_ntwk_addres if DNAT else None,translated_dest_port if TDPort else None))

            source_address_range = list(ipaddress.ip_network(source_ntwk_addres+'/22').hosts())[3:]
            destination_address = list(ipaddress.ip_network(destination_ntwk_addres+'/22').hosts())[3:]
            # translated_source_address = list(ipaddress.ip_network(translated_source_ntwk_addres+'/22').hosts())[3:]
            translated_destination_address = list(ipaddress.ip_network(translated_destination_ntwk_addres+'/22').hosts())[3:]
            for i in range(0,count):
                prio[str(priority)]= {
                    "dir": direction,
                    "enable": True,
                    "comment": "",
                    "gms_marked": False,
                    "match": {
                      "intf": lanInterfaceName+"."+str(vlanIdStart) if lanInterfaceName != "any" else "any",
                      "proto": "any",
                      "src_subnet": str(source_address_range[i])+"/32",
                      "dst_subnet": str(destination_address[i])+"/32",
                      "dst_port": dest_port+i
                    },
                    "set": {
                          # "trans_src":  str(translated_source_address[i])+"/32" if SNAT else "",
                        "trans_src":nat_pools[j*no_of_interfacs+i],
                        "trans_dst": str(translated_destination_address[i])+"/32" if DNAT else "",
                        "trans_dport": translated_dest_port+i if TDPort == True else ""
                    }
                  }
                priority += 1
            vlanIdStart += 1
        nat_rule_data = {}
        # nat_rule_data['map1'] = {'prio': prio}
        out = applianceGetBySp(RestURL.NAT_SET_MAPS, sp)
        out['map1']['prio'].update(prio)
        appliancePostBySp(RestURL.NAT_SET_MAPS, out, sp)
        time.sleep(60)

    data = {}