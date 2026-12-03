import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc25_nac_dot1x_auth_vrf
]
class TestTC25NACDot1xAuthVrf(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76810: Auth Type - dot1x: Verify that valid station is authenticated and sdwan/internet/self-gen/self-destined packets are allowed + non-default segment
        author: rbaranwal
        Test Steps:
            1. Enable Segmentation
            2. Assign lan interface to non-default VRF.
            3. Add loopback interface
            4. Configure Dot1x Auth on appliance lan interface with server source interface as loopback interface.
            5. Start wpa client on TG
            6. Send ping traffic to remote TG/Clearpass
            7. Verify nac station is authenticated
            8. Verify flows on orch.
            9. Abort the ping traffic
            10. flap the lan interface to clear authenticated stations
            11. start wpa client with fail config on TG
            12. Send ping traffic to remote TG/Clearpass
            13.  Verify nac station is not authenticated
            14. Verify flows on orch.

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc25_nac_dot1x_auth_vrf(self):
        self.vrf_init()
        self.enable_vrf()
        self.add_segments()
        time.sleep(120)
        self.create_static_route(self.sp2, vrf=self.all_segments[1], subnet=(lab_credentials.get('ip_1162') + "/24"), nhop=(lab_credentials.get('ip_0966')),
                                 interface="lan0")
        self.create_static_route(self.sp2, vrf=self.all_segments[0], subnet=(lab_credentials.get('ip_1162') + "/24"), nhop=(lab_credentials.get('ip_0966')),
                                 interface="lan0")
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" %
                                          (self.tg_route_subnet_gws[2], self.tg_route_subnet_gws[3]))
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.all_segments[0])
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.all_segments[1])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=[self.all_segments[0]],
                                           zones=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4]], vrfs=[self.all_segments[0]],
                                           zones=["Default"], only_vrf_update=True)

        self.addloopback_vrf(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask,
                             vrf=self.all_segments[0], zone=self.loopbackzone)
        self.step.genStep("Wait for 120 secs")
        time.sleep(120)
        self.configure_dot1x_auth(self.sp1, server_interface=self.loopbackint)
        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.abortPingTraffic(self.tg_client1)
        self.resetFlows()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(10)
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf")
        time.sleep(60)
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.resetFlows()

        # Change interface Vrf from Non-default to Non-default VRF
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=[self.all_segments[1]],
                                           zones=["Default"], only_vrf_update=True)
        # self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4]], vrfs=[self.all_segments[1]],
        #                                    only_vrf_update=True)
        self.addIntersegment_DNAT(src_segment=self.all_segments[1], dst_segment=self.all_segments[0],
                                  dst_ip=self.remote_dst_ip + "/32")
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[1],
                                   dst_segment=self.all_segments[0], action="allow")
        time.sleep(120)
        #self.configure_dot1x_auth(self.sp1, server_source_ip_interface="lo0")
        # self.sendPingTraffic(self.tg_client1, '<redacted-ip>')
        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.abortPingTraffic(self.tg_client1)
        self.resetFlows()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(60)
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf")
        time.sleep(60)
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.resetFlows()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        self.deleteIntersegment_DNAT(segment=self.all_segments[1])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4], self.dep_interfaces[1]],
                                           vrfs=[self.all_segments[1], self.all_segments[1]],
                                           zones=["Default", "Default"], only_vrf_update=True)

        self.addIntersegment_DNAT(src_segment=self.all_segments[0], dst_segment=self.all_segments[1],
                                  dst_ip=self.remote_dst_ip + "/32")
        self.addIntersegment_DNAT(src_segment=self.all_segments[0], dst_segment=self.all_segments[1],
                                  dst_ip=self.remote_dst_ip_1 + "/32", priority="20010")
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[0],
                                   dst_segment=self.all_segments[1], action="allow")

        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip_1)
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO9-ECVC_Default'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip_1,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.abortPingTraffic(self.tg_client1)
        self.resetFlows()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(10)
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf")
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                      eap_state="FAILURE2 (UNAUTHORIZED)",
                                      auth_type="802.1x")

        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip_1)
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip_1,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.resetFlows()
        self.remove_nac_config(self.sp1)
        self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=['Default'],
                                           zones=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4], self.dep_interfaces[1]],
                                           vrfs=['Default', 'Default'], zones=["Default", "Default"], only_vrf_update=True)
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        self.delete_segments()
        self.disable_vrf()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

