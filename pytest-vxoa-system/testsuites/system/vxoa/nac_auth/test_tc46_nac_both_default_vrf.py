import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.test_tc46_nac_both_default_vrf
]
class TestTC46NACBothAuthDefaultVRF(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-79554: Auth Type Both : Verify that dot1x takes precedence over mac based authentication + segmentation disabled

        author: rbaranwal
        Test Steps:
            1. Enable Segmentation
            2. Configure Both Auth on appliance, with dot1x and mac auth profiles
            3. Start wpa client on TG
            4. Send ping traffic to remote TG/Clearpass
            5. Verify nac station is authenticated with dot1x auth and not mac auth.
            6. Verify flows on orch.
            7. Abort ping traffic
            8. Stop wpa client on TG
            9. Flap lan0 interface on appliance, to clear authenticated stations
            10. Start ping traffic to remote TG/Clearpass
            11. Verify nac station is authenticated with mac auth
            12. Start wpa client on TG
            13. Verify that dot1x auth preempts for existing mac authenticated stations
            14. Add loopback interface in non-default vrf
            15. Configure auth profile with server source interface as loopback interface
            16. Configure lan interface on peer appliance in different non-default vrf.
            17. Configure Both Auth on appliance, with dot1x and mac auth profiles
            18. Start wpa client on TG
            19. Send ping traffic to remote TG/Clearpass
            20. Verify nac station is authenticated with dot1x auth and not mac auth.
            21. Verify flows on orch.
            22. Abort ping traffic
            23. Stop wpa client on TG
            24. Flap lan0 interface on appliance, to clear authenticated stations
            25. Start ping traffic to remote TG/Clearpass
            26. Verify nac station is authenticated with mac auth
            27. Start wpa client on TG
            28. Verify that dot1x auth preempts for existing mac authenticated stations

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC
        Keyword: NAC Authentication
        Category/Group: NAC
    """

    def init(self):
        pass

    def test_tc46_nac_both_default_vrf(self):
        self.vrf_init()
        self.enable_vrf()
        self.add_segments()
        self.configure_both_auth(self.sp1)
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")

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

        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC")
        self.abortPingTraffic(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.all_segments[0])
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.all_segments[1])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=[self.all_segments[1]],
                                           zones=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4]], vrfs=[self.all_segments[0]],
                                           zones=["Default"], only_vrf_update=True)
        self.addloopback_vrf(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask, vrf=self.all_segments[0],
                             zone=self.loopbackzone)
        self.addIntersegment_DNAT(src_segment=self.all_segments[1], dst_segment=self.all_segments[0],
                                  dst_ip=self.remote_dst_ip + "/32")
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[1],
                                   dst_segment=self.all_segments[0], action="allow")
        self.configure_both_auth(self.sp1, server_interface=self.loopbackint)
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")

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

        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC")

        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)

        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")

    def tearDown(self):
        self.deleteIntersegment_DNAT(segment=self.all_segments[1])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=['Default'],
                                           zones=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4], self.dep_interfaces[1]],
                                           vrfs=['Default', 'Default'], zones=["Default", "Default"],
                                           only_vrf_update=True)
        self.remove_nac_config(self.sp1)
        self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint])
        self.delete_segments()
        self.disable_vrf()
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
