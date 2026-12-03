import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc02_nac_mac_auth_vlan
]
class TestTC02NACMacAuthVlan(SystemVxoaNACAuthTemp, TestCase):
    """
            VXOA-76753: Auth Type - mac: Verify that valid station is authenticated
                        and sdwan/internet/self-gen/self-destined packets are allowed
                        + vlan intf + segmentation disabled
            author: rbaranwal
            Test Steps:
                1. Add sub-interface to lan interface of appliance
                2. Configure VLAN on TG
                3. Configure MAC Auth on appliance for subinterface configured.
                2. Send ping traffic to remote TG/Clearpass
                3. Verify nac station is authenticated
                4. Verify flows on orch.
                5. Abort ping traffic
                6. Verify self-destined traffic is allowed
                7. Verify self-generated traffic is allowed
            Topology:

            Supported VXOA version: 9.5.4+
            Feature: NAC Authentication
            Keyword: NAC Authentication
            Category/Group: NAC Authentication
        """

    def init(self):
        pass

    def test_tc02_nac_mac_auth_vlan(self):
        self.step.genStep("Adding sub-interface to lan interface of appliance")
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.configure_mac_auth(self.sp1, apply_interface=self.sub_int_1_subint)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO9-ECVC_Default'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_vlan_int_1_ip, dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.verify_self_destined_traffic_authenticated(self.tg_client1, self.sp1, lan_interface=self.sub_int_1_subint, src_ip=self.tg_vlan_int_1_ip, dst_ip=self.sub_int_1_ip)
        self.verify_self_generated_traffic_authenticated(self.sp1, self.tg_client1, lan_interface=self.sub_int_1_subint, src_ip=self.sub_int_1_ip, dst_ip=self.tg_vlan_int_1_ip)

    def tearDown(self):
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.del_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip, vlan=self.sub_int_1_vlan)
        self.remove_interface_from_nac_config(self.sp1, self.sub_int_1_subint)
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" % (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])