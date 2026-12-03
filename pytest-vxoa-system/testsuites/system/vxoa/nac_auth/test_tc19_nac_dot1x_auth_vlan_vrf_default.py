import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc19_nac_dot1x_auth_vlan_vrf_default
]
class TestTC19NACDot1xAuthVlanVrfDefault(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76804: Auth Type - Dot1x: Verify that valid station is authenticated and
                    sdwan/internet/self-gen/self-destined packets are allowed + vlan intf + default segment

        author: rbaranwal
        Test Steps:
            1. Configure sub interface on appliance
            1. Enable Segmentation
            2. Configure Dot1x Auth on appliance lan sub interface
            3. Start wpa client on TG
            4. Send ping traffic to remote TG/Clearpass
            5. Verify nac station is authenticated
            6. Verify flows on orch.
            7. Abort the ping traffic
            8. flap the lan interface to clear authenticated stations
            9. start wpa client with fail config on TG
            10. Send ping traffic to remote TG/Clearpass
            11.  Verify nac station is not authenticated
            12. Verify flows on orch.

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc19_nac_dot1x_auth_vlan_vrf_default(self):
        self.step.genStep("Adding sub-interface to lan interface of appliance")
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.vrf_init()
        self.enable_vrf()
        time.sleep(120)
        self.configure_dot1x_auth(self.sp1, apply_interface=self.sub_int_1_subint)
        # Authenticate interface with wpa client from TG.
        self.wpa_dot1x_auth_request(self.tg_client1, intf=self.tg_vlan_int_1_int + "." + self.tg_vlan_int_1_vlan)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")

        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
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


        self.verify_self_destined_traffic_authenticated(self.tg_client1, self.sp1, lan_interface=self.sub_int_1_subint,
                                                        src_ip=self.tg_vlan_int_1_ip, dst_ip=self.sub_int_1_ip)
        self.verify_self_generated_traffic_authenticated(self.sp1, self.tg_client1, lan_interface=self.sub_int_1_subint,
                                                         src_ip=self.sub_int_1_ip, dst_ip=self.tg_vlan_int_1_ip)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.abortPingTraffic(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(60)
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf",
                                    intf=self.tg_vlan_int_1_int + "." + self.tg_vlan_int_1_vlan)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                      eap_state="FAILURE2 (UNAUTHORIZED)",
                                      auth_type="802.1x")

        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Policy Drop'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Reason',
             'value': 'Dropped - MAC Not authenticated'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_vlan_int_1_ip, dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))


        self.verify_self_destined_traffic_unauthenticated(self.tg_client1, self.sp1, lan_interface=self.sub_int_1_subint,
                                                        src_ip=self.tg_vlan_int_1_ip, dst_ip=self.sub_int_1_ip)
        self.verify_self_generated_traffic_unauthenticated(self.sp1, self.tg_client1, lan_interface=self.sub_int_1_subint,
                                                         src_ip=self.sub_int_1_ip, dst_ip=self.tg_vlan_int_1_ip)

    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.delete_segments()
        self.disable_vrf()
        self.del_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip, vlan=self.sub_int_1_vlan)
        self.remove_interface_from_nac_config(self.sp1, self.sub_int_1_subint)
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" %
                                          (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

