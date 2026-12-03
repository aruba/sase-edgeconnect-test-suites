import pytest
import unittest

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp
import ipaddress
import threading


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.test_15_NAT_scale_24_interface_256_rule_outbound_snat_dnat_dpat_with_zbf
]
class Test15NATScaleAutomation24Intf256RulesOutboundSNATDNATDPATWithZBF(SystemVxoaNATScaleTemp,TestCase):
    """
    NAT Outbound 24 interface 256 rules SNAT_dnat_DPAT with ZBF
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
        self.count = 256
        self.no_of_interfacs = 24
        self.init()
        self.direction = "outbound"
        #self.lanInterfaceName = "any"
        self.zones = ['red','blue','green','yellow']
        self.zones_list = self.zones * 6
        self.create_zones(zones=self.zones)
        self.zones_eeenable()
        self.zone_id = [1, 2, 3, 4]
        self.zones_id_list=[1,2,3,4]*6



    def test_15_NAT_scale_24_interface_256_rule_outbound_snat_dnat_dpat_with_zbf(self):
        self.step.genStep('NAT Scale Automation 24 int 256 rules outbound+snat+dnat+dpat with ZBF')
        self.config_zone_on_subinterface(self.lanInterfaceName,self.appliance_a1,self.zones_id_list)
        self.config_zone_on_subinterface(self.lanInterfaceName, self.appliance_b, self.zones_id_list)
        self.port_handle = self.create_device_on_spirent()
        # add static route for natted ip to get 2 way traffic
        self.scale_out_branch_nat_rules(lanInterfaceName=self.lanInterfaceName, vlanIdStart=self.vlanIdStart, count=self.count, sp=self.appliance_a1,
                                        direction="outbound", TDPort=True, SNAT=True, DNAT=True,
                                        source_ntwk_address=self.source_network_address,
                                        translated_source_ntwk_address=self.snat_network_address,
                                        translated_destination_ntwk_address=self.dest_network_address,
                                        destination_ntwk_address=self.dnat_network_address,no_of_interfacs=self.no_of_interfacs)
        self.verify_nat_rule_config_on_cli(sp_sess=self.app_sess_a1, direction=self.direction)
        self.app_sess_a1.execute("subnet %s/16" % self.snat_network_address[0])
        self.spirent_create_traffic(self.port_handle[0],self.source_address,self.dnat,self.subinterface_ip_address,
                                        src_port = self.src_port_start,dst_port=self.dest_port_start)
        self.spirent_create_traffic(self.port_handle[1], self.dest_address,self.snat,
                                        self.dest_subinterface_ip_address,src_port=self.dpat_port_start,dst_port=self.src_port_start)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        time.sleep(60)
        self.verify_flow_details_with_threads(DNAT=True,SNAT=True,DPAT=True,direction='outbound',zones=self.zones_list,
                                              action="Allow",source_network_address=self.source_network_address,
                                         snat_network_address=self.snat_network_address,dnat_network_address=self.dnat_network_address,
                                         dest_network_address=self.dest_network_address,no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.spirent_verify_traffic_stats(self.port_handle)
        self.resetFlows(spsessions=[self.app_sess_a1, self.app_sess_b])
        ### deny and verify ####
        self.step.genStep("Deny traffic by editing sec pol and verify flows by resending traffic")
        self.configureSecpol_to_deny(ids=self.zone_id,action="deny")
        self.step.genStep("wait for 5 mins to get flow removed from ended flows")
        time.sleep(400)
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        time.sleep(120)
        self.verify_flow_details_with_threads(DNAT=True, SNAT=True, DPAT=True, direction='outbound',
                                              zones=self.zones_list,
                                              action="Deny",uptime="term5m",source_network_address=self.source_network_address,
                                         snat_network_address=self.snat_network_address,dnat_network_address=self.dnat_network_address,
                                         dest_network_address=self.dest_network_address,no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.resetFlows(spsessions=[self.app_sess_a1, self.app_sess_b])

        ### allow and verify ####

        self.step.genStep("Allow traffic by editing sec pol and verify flows by resending traffic")
        self.configureSecpol_to_deny(ids=self.zone_id, action="allow")
        self.spirent_clear_stats()
        self.spirent_start_traffic(self.port_handle)
        time.sleep(60)
        self.verify_flow_details_with_threads(DNAT=True, SNAT=True, DPAT=True, direction='outbound',
                                              zones=self.zones_list,
                                              action="Allow",source_network_address=self.source_network_address,
                                         snat_network_address=self.snat_network_address,dnat_network_address=self.dnat_network_address,
                                         dest_network_address=self.dest_network_address,no_of_interfacs=self.no_of_interfacs)
        self.spirent_stop_traffic()
        self.spirent_verify_traffic_stats(self.port_handle)
        self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
        self.spirent_remove_traffic_config()
        self.resetFlows(spsessions=[self.app_sess_a1, self.app_sess_b])


    def tearDown(self):
        try:
            self.config_2_nat_rule_for_cleanup(sp=self.appliance_a1)
            self.app_sess_a1.execute("no subnet %s/16" % self.snat_network_address[0])
            self.remove_zones()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.cleanup()

    def config_zone_on_subinterface(self,laninterfacename, sp,zones):
        json_data_of_sub_interface = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        for i,mIf in enumerate(json_data_of_sub_interface['modeIfs']):
            if mIf['ifName'] == laninterfacename:
                subinterface_iprange = []
                for j,item in enumerate(mIf["applianceIPs"][1:]):
                    item['zone'] = zones[j]
                logger.info(mIf["applianceIPs"][1:])
                json_data_of_sub_interface['modeIfs'][i]=mIf
                break
        self.step.genStep("deploying sub intf with zones")
        appliancePostBySp(RestURL.DEPLOYMENT, json_data_of_sub_interface, sp)


    def create_zones(self,zones=None):
        zones_nextid_data = getGmsRestSession(GmsRestURL.ZONES_NEXTID)
        zone_next_id = int(zones_nextid_data["nextId"])
        zone_data = {}
        for zone in zones:
            zone_data[str(zone_next_id)] = {"name": zone}
            zone_next_id += 1
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        time.sleep(120)

    def remove_zones(self):
        zone_data = {}
        postGmsRestSession(GmsRestURL.ZONES, zone_data)
        time.sleep(120)

    def zones_eeenable(self):
        data = {"enable": True}
        postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, data)
        time.sleep(60)

    def configureSecpol_to_deny(self,ids=None,action="allow"):
        secmaps_list = {'data': {'map1': {}}}
        for id in ids:
            secmaps = {
                str(id) + "_" + str(id): {
                    "prio": {
                        "65535": {
                            "comment": "",
                            "gms_marked": False,
                            "match": {
                                "acl": ""
                            },
                            "misc": {
                                "rule": "enable",
                                "logging": "disable",
                                "logging_priority": "0"
                            },
                            "set": {
                                "action": action
                            }
                        }
                    }
                }
            }
            secmaps_list['data']['map1'].update(secmaps)
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps_list, self.appliance_a1)
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps_list, self.appliance_b)
        time.sleep(90)