import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc51_nac_mac_auth_vlan_change
]
class TestTC51NACMACAuthVlanChange(SystemVxoaNACAuthTemp, TestCase):
    """
            VXOA-79558: Verify mac auth station is moved from one L3 segment to another L3 segment + VRF disabled

            author: rbaranwal
            Test Steps:
                1. Configure Mac Auth Profile on appliance sub interface
                2. Configure VLAN on TG.
                3. Send ping traffic to remote TG/Clearpass
                4. Verify nac station is authenticated
                5. Abort ping traffic
                6. Start ping traffic from another vlan interface eth1.37
                7. Verify nac station is authenticated

            Topology:

            Supported VXOA version: 9.5.4+
            Feature: NAC Authentication
            Keyword: NAC Authentication
            Category/Group: NAC Authentication
        """

    def init(self):
        pass

    def test_tc51_nac_mac_auth_vlan_change(self):

        self.step.genStep("Adding sub-interface to lan interface of appliance")
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.add_sub_interface(self.sp1, self.sub_int_2_int, self.sub_int_2_ip,
                               vlan=self.sub_int_2_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_2_vlan, self.tg_vlan_int_2_int,
                               self.tg_vlan_int_2_ip, self.tg_vlan_int_2_gw, dst_net=self.tg_vlan_int_2_route)
        self.configure_mac_auth(self.sp1, apply_interface=self.sub_int_1_subint)
        self.apply_nac_policies(self.sp1, self.sub_int_2_subint, "aaa_prof", "mac")

        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC", interface=self.sub_int_2_subint)
        time.sleep(30)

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
        self.abortPingTraffic(self.tg_client1)
        self.tg_client1['tgsess'].execute(('route del -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_2_ip)
        self.tg_client1['tgsess'].execute(('route add -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_1_ip)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="MAC", interface=self.sub_int_1_subint)
                break
            except Exception as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)
        self.abortPingTraffic(self.tg_client1)
        # Delete sub interface from TG, to make sure no packets are going on self.sub_int_2_subint interface
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_2_vlan, self.tg_vlan_int_2_int, self.tg_vlan_int_2_ip)
        time.sleep(30)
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

    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.del_sub_interface(self.sp1, 'lan0', self.sub_int_1_ip, vlan=self.tg_vlan_int_1_vlan)
        self.del_sub_interface(self.sp1, 'lan0', self.sub_int_2_ip, vlan=self.tg_vlan_int_2_vlan)
        self.remove_interfaces_from_nac_config(self.sp1, [self.sub_int_1_subint, self.sub_int_2_subint])
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        #self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_2_vlan, self.tg_vlan_int_2_int, self.tg_vlan_int_2_ip)
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" %
                                          (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

