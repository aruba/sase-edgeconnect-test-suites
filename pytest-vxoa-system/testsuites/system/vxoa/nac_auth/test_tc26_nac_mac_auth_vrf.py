import lab_credentials
import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc26_nac_mac_auth_vrf
]
class TestTC25NACMACAuthVrf(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76811: Auth Type - mac: Verify that valid station is authenticated and sdwan/internet/self-gen/self-destined packets are allowed + non-default segment

        author: rbaranwal
        Test Steps:
            1. Enable Segmentation
            2. Add Loopback interface on non-default VRF vrf1.
            3. Configure MAC Auth on appliance lan interface in non-default vrf1 vrf with server source interface as loopback interface.
            4. Send ping traffic to remote TG/Clearpass
            5. Verify nac station is authenticated
            6. Verify flows on orch.
            7. Flap interface lan0 to clear the authenticated stations
            8. Configure enforcement policy to reject TG mac address
            9. Send ping traffic to remote TG/Clearpass
            10. Verify nac station is not authenticated
            11. Verify flows on orch.
            12. Flap interface lan0 to clear the authenticated stations
            13. Configure lan interface to other non-default vrf vrf2
            14. Send ping traffic to remote TG/Clearpass
            15. Verify nac station is authenticated
            16. Verify flows on orch.
            17. Flap interface lan0 to clear the authenticated stations
            18. Configure enforcement policy to reject TG mac address
            19. Send ping traffic to remote TG/Clearpass
            20. Verify nac station is not authenticated
            21. Verify flows on orch.
            22. Configure lan interface on remote appliance to vrf2.
            23. Send ping traffic to remote TG/Clearpass
            24. Verify nac station is authenticated
            25. Verify flows on orch.
            26. Flap interface lan0 to clear the authenticated stations
            27. Configure enforcement policy to reject TG mac address
            28. Send ping traffic to remote TG/Clearpass
            29. Verify nac station is not authenticated
            30. Verify flows on orch.

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc26_nac_mac_auth_vrf(self):
        self.vrf_init()
        self.enable_vrf()
        self.add_segments()
        self.create_static_route(self.sp2, vrf=self.all_segments[1], subnet=(lab_credentials.get('ip_1162') + "/24"), nhop=(lab_credentials.get('ip_0966')),
                                 interface="lan0")
        self.create_static_route(self.sp2, vrf=self.all_segments[0], subnet=(lab_credentials.get('ip_1162') + "/24"), nhop=(lab_credentials.get('ip_0966')),
                                 interface="lan0")
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.all_segments[0])
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1, self.sp2], vrf=self.all_segments[1])
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=[self.all_segments[0]],
                                           zones=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[4]], vrfs=[self.all_segments[0]],
                                           zones=["Default"], only_vrf_update=True)

        self.addloopback_vrf(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackzone, vrf=self.all_segments[0], zone=self.loopbackzone)
        self.step.genStep("Wait for 120 secs")
        time.sleep(120)
        self.configure_mac_auth(self.sp1, server_interface=self.loopbackint)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC")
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

        self.abortPingTraffic(self.tg_client1)
        self.resetFlows()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(60)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.mac_addresses[0].split(':')),
            "value": ''.join(self.invalid_mac_addresses[0].split(':'))
        }
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                      eap_state="FAILURE2 (UNAUTHORIZED)",
                                      auth_type="MAC")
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
        self.resetFlows()
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':'))
        }
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        # Change interface Vrf from Non-default to Non-default VRF
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=[self.all_segments[1]],
                                           zones=["Default"], only_vrf_update=True)
        self.addIntersegment_DNAT(src_segment=self.all_segments[1], dst_segment=self.all_segments[0],
                                  dst_ip=self.remote_dst_ip + "/32")
        self.addSecurityPolicy_vrf(src_zone='Default', dst_zone='Default', src_segment=self.all_segments[1],
                                   dst_segment=self.all_segments[0], action="allow")
        time.sleep(120)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC")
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

        self.abortPingTraffic(self.tg_client1)
        self.resetFlows()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(10)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.mac_addresses[0].split(':')),
            "value": ''.join(self.invalid_mac_addresses[0].split(':'))
        }
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                      eap_state="FAILURE2 (UNAUTHORIZED)",
                                      auth_type="MAC")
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
        self.resetFlows()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':'))
        }
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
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

        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip_1)
        time.sleep(60)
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip_1,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.abortPingTraffic(self.tg_client1)
        self.resetFlows()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(60)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.mac_addresses[0].split(':')),
            "value": ''.join(self.invalid_mac_addresses[0].split(':'))
        }
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip_1)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                      eap_state="FAILURE2 (UNAUTHORIZED)",
                                      auth_type="MAC")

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
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':'))
        }
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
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

