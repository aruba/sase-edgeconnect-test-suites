import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.test_tc16_nac_dot1x_auth_multiple_stations
]
class TestTC16NACDot1xAuthMultipleStations(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76801: Auth Type - Dot1x: Verify that multiple valid stations on lan are authenticated and
                    sdwan/internet/self-gen/self-destined packets are allowed + default segment
        author: rbaranwal
        Test Steps:
            1. Configure Dot1x Profile on appliance lan interface
            2. Start wpa client on TGs.
            3. Send ping traffic to remote TG/Clearpass
            4. Verify nac station is authenticated for both TGs
            5. Verify flows on orch.
            6. Abort ping traffic
            7. Stop wpa client on TGs
            8. flap lan0 interface to clear authenticated stations
            9. Start wpa client with fail config on TGs
            10. Verify nac stations are not authenticated.
            11. Verify flows on orch.

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc16_nac_dot1x_auth_multiple_stations(self):
        self.configure_dot1x_auth(self.sp1)

        # Authenticate interface with wpa client from TG.
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.wpa_dot1x_auth_request(self.tg_client2)
        time.sleep(90)
        for i in [0, 1]:
            self.verify_nac_station_state(self.sp1, self.mac_addresses[i], pae_state="AUTHENTICATED",
                                          eap_state="SUCCESS2 (AUTHORIZED)",
                                          auth_type="802.1x")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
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

        self.sendPingTraffic(self.tg_client2, self.remote_dst_ip)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO9-ECVC_Default'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client2['datapath_ip'], dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.abortPingTraffic(self.tg_client2)
        self.wpa_dot1x_auth_stop(self.tg_client2)

        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(30)
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf")
        self.wpa_dot1x_auth_request(self.tg_client2, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf")
        time.sleep(30)
        for j in [0, 1]:
            if j == 0:
                self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
            else:
                self.sendPingTraffic(self.tg_client2, self.remote_dst_ip)
            self.verify_nac_station_state(self.sp1, self.mac_addresses[j], pae_state="HELD",
                                          eap_state="FAILURE2 (UNAUTHORIZED)",
                                          auth_type="802.1x")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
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

        self.sendPingTraffic(self.tg_client2, self.remote_dst_ip)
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client2['datapath_ip'], dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))


    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.abortPingTraffic(self.tg_client2)
        self.wpa_dot1x_auth_stop(self.tg_client2)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
