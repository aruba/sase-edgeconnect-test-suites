import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc42_nac_dot1x_auth_dynamic_authorization_timeout
]
class TestTC42NACDot1xAuthDynamicAuthorizationTimeout(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-79550: DA - dot1x: Verify session timeout using dynamic autherisation with segmenation disabled

        author: rbaranwal
        Test Steps:
            1. Configure Dot1x Auth on appliance lan interface
            2. Send ping traffic to remote TG/Clearpass
            3. Verify nac station is authenticated
            4. Verify flows on orch.
            5. Get connected time for authenticated station.
            6. Configure dynamic authorization server.
            7. Trigger Dynamic Authorization from clearpass server
            8. Verify that station is still authenticated
            9. Verify connected time is same as previous value.
            10. Configure dynamic authorization in mac auth profile.
            11. Trigger Dynamic Authorization disconnect from clearpass server
            12. Verify station is not authenticated any more after timeout period.
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc42_nac_dot1x_auth_dynamic_authorization_timeout(self):
        self.configure_dot1x_auth(self.sp1)
        self.step.genStep("Adding Dynamic authorization server")
        self.add_nac_server(self.sp1, server_name="srv_da", server_ip_addr=self.remote_dst_ip,
                            port="3799", secret_key="Testing123", interface="wan0")
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.abortPingTraffic(self.tg_client1)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")
        connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        self.trigger_dynamic_authorization(mac_addr=self.mac_addresses[0], da_enf_profile="Ecorg-COA-Session-Timeout")
        time.sleep(150)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")
        new_connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        assert_true(connected_time == new_connected_time,
                    "Error: With dynamic authorization not configured to aaa_profile, "
                    "the session is getting re-authenticated with dynamic authorization disconnect")
        self.configure_dynamic_authorization(self.sp1, da_server="srv_da", aaa_prof="aaa_prof")
        time.sleep(90)
        connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        self.trigger_dynamic_authorization(mac_addr=self.mac_addresses[0], da_enf_profile="Ecorg-COA-Session-Timeout")
        # Timeout is set for 120secs in profile, verify in 1 minute first
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")
        new_connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        assert_true(connected_time == new_connected_time, "Error: Session reauthenticated before timeout")
        # Wait for 60 secs more, so that Timeout of 120 secs is elapsed
        time.sleep(60)
        # Verify that nac station is disconnected and no entry present in output.
        all_status = self.get_nac_status(self.sp1)
        for id in all_status['nacStatus']:
            status = all_status["nacStatus"][id]
            if status["macAddr"] == self.mac_addresses[0]:
                assert_true(False, "Error: The MAC entry is still present in output, It should have been disconnected.")
                break

    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])