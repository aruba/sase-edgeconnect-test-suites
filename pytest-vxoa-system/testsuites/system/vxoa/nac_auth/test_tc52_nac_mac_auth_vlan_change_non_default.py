import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc52_nac_mac_auth_vlan_change_non_default
]
class TestTC51NACMACAuthVlanChangeNonDefault(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-79559: Verify Mac Auth station is moved from one L3 segment to another L3 segment + VRF enabled + Non-default segment

        author: rbaranwal
        Test Steps:
            1. Enable Segmentation
            2. Configure non-default vrf on appliance lan interface
            3. Configure loopback interface in non-default vrf
            4. Add sub interface in non-default vrf.
            5. Configure Mac Auth Profile on appliance sub interface with server source interface as loopback interface
            6. Configure VLAN on TG.
            7. Send ping traffic to remote TG/Clearpass
            8. Verify nac station is authenticated
            9. Abort ping traffic
            10. Start ping traffic from another vlan interface eth1.37
            11. Verify nac station is authenticated

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc52_nac_mac_auth_vlan_change_non_default(self):
        self.vrf_init()
        self.enable_vrf()
        self.add_segments()
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.all_segments[0])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=[self.all_segments[0]],
                                           zones=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4]], vrfs=[self.all_segments[0]],
                                           zones=["Default"], only_vrf_update=True)

        self.addloopback_vrf(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask,
                             vrf=self.all_segments[0], zone=self.loopbackzone)
        self.step.genStep("Wait for 120 secs")
        time.sleep(120)
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True, vrf=self.all_segments[0])
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.add_sub_interface(self.sp1, self.sub_int_2_int, self.sub_int_2_ip,
                               vlan=self.sub_int_2_vlan, wanNexthop=None, lanSide=True, vrf=self.all_segments[0])
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_2_vlan, self.tg_vlan_int_2_int,
                               self.tg_vlan_int_2_ip, self.tg_vlan_int_2_gw, dst_net=self.tg_vlan_int_2_route)
        self.tg_client1['tgsess'].execute(('route del -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_2_ip)
        self.tg_client1['tgsess'].execute(('route add -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_1_ip)

        self.configure_mac_auth(self.sp1, server_interface=self.loopbackint, apply_interface=self.sub_int_1_subint)
        self.apply_nac_policies(self.sp1, self.sub_int_2_subint, "aaa_prof", "mac")

        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC", interface=self.sub_int_1_subint)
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

        self.abortPingTraffic(self.tg_client1)
        self.tg_client1['tgsess'].execute(('route del -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_1_ip)
        self.tg_client1['tgsess'].execute(('route add -net ' + lab_credentials.get('ip_0942') + '/16 gw %s') % self.sub_int_2_ip)
        time.sleep(10)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="MAC", interface=self.sub_int_2_subint)
                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)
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
        self.remove_nac_config(self.sp1)
        self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=['Default'], zones=["Default"],
                                           only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4], self.dep_interfaces[1]],
                                           vrfs=['Default', 'Default'], zones=["Default", "Default"], only_vrf_update=True)
        self.del_sub_interface(self.sp1, 'lan0', self.sub_int_1_ip, vlan=self.tg_vlan_int_1_vlan)
        self.del_sub_interface(self.sp1, 'lan0', self.sub_int_2_ip, vlan=self.tg_vlan_int_2_vlan)
        self.remove_interfaces_from_nac_config(self.sp1, [self.sub_int_1_subint, self.sub_int_2_subint])
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_2_vlan, self.tg_vlan_int_2_int, self.tg_vlan_int_2_ip)
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" %
                                          (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.delete_segments()
        self.disable_vrf()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

