import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.test_tc45_nac_both_auth
]
class TestTC45NACBothAuth(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-79553: Auth Type Both : Verify that dot1x takes precedence over mac based authentication + segmentation disabled

        author: rbaranwal
        Test Steps:
            1. Configure Both Auth on appliance, with dot1x and mac auth profiles
            2. Start wpa client on TG
            2. Send ping traffic to remote TG/Clearpass
            3. Verify nac station is authenticated with dot1x auth and not mac auth.
            4. Verify flows on orch.
            5. Abort ping traffic
            6. Stop wpa client on TG
            8. Flap lan0 interface on appliance, to clear authenticated stations
            9. Start ping traffic to remote TG/Clearpass
            10. Verify nac station is authenticated with mac auth
            11. Start wpa client on TG
            12. Verify that dot1x auth preempts for existing mac authenticated stations

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC
        Keyword: NAC Authentication
        Category/Group: NAC
    """

    def init(self):
        pass

    def test_tc45_nac_both_auth(self):
        self.configure_both_auth(self.sp1)
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")

        time.sleep(120)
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
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
