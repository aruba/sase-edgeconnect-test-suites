import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc49_nac_dot1x_auth_vlan_change
]
class TestTC49NACDot1xAuthVlanChange(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-79556: Verify dot1x station is moved from one L3 segment to another L3 segment + VRF disabled

        author: rbaranwal
        Test Steps:
            1. Configure Dot1x Profile on appliance sub interface
            2. Configure VLAN on TG.
            3. Start wpa client on TG on vlan interface eth1.27.
            4. Send ping traffic to remote TG/Clearpass
            5. Verify nac station is authenticated
            6. Abort ping traffic
            7. Start wpa client on TG on vlan interface eth1.37.
            8. Start ping traffic from another vlan interface eth1.37
            9. Verify nac station is authenticated

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc49_nac_dot1x_auth_vlan_change(self):
        self.step.genStep("Adding sub-interface to lan interface of appliance")
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.add_sub_interface(self.sp1, self.sub_int_2_int, self.sub_int_2_ip,
                               vlan=self.sub_int_2_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_2_vlan, self.tg_vlan_int_2_int,
                               self.tg_vlan_int_2_ip, self.tg_vlan_int_2_gw, dst_net=self.tg_vlan_int_2_route)
        self.tg_client1['tgsess'].execute(('route del -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_2_ip)
        self.tg_client1['tgsess'].execute(('route add -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_1_ip)
        self.configure_dot1x_auth(self.sp1, apply_interface=self.sub_int_1_subint)
        self.apply_nac_policies(self.sp1, self.sub_int_2_subint, "aaa_prof", "dot1x")
        # Authenticate interface with wpa client from TG.
        self.wpa_dot1x_auth_request(self.tg_client1, intf=self.tg_vlan_int_1_int + "." + self.tg_vlan_int_1_vlan)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x", interface=self.sub_int_1_subint)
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
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.abortPingTraffic(self.tg_client1)
        self.tg_client1['tgsess'].execute(('route del -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_1_ip)
        self.tg_client1['tgsess'].execute(('route add -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_2_ip)
        self.wpa_dot1x_auth_request(self.tg_client1, intf=self.tg_vlan_int_2_int + "." + self.tg_vlan_int_2_vlan)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x", interface=self.sub_int_2_subint)
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO9-ECVC_Default'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_vlan_int_2_ip, dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.del_sub_interface(self.sp1, 'lan0', self.sub_int_1_ip, vlan=self.tg_vlan_int_1_vlan)
        self.del_sub_interface(self.sp1, 'lan0', self.sub_int_2_ip, vlan=self.tg_vlan_int_2_vlan)
        self.remove_interfaces_from_nac_config(self.sp1, [self.sub_int_1_subint, self.sub_int_2_subint])
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_2_vlan, self.tg_vlan_int_2_int, self.tg_vlan_int_2_ip)
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" %
                                          (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

