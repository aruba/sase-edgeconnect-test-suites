import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc23_nac_dot1x_auth_ignore_EAPOL_Start
]
class TestTC23NACDot1xAuthIgnoreEAPOLStart(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76808: Dot1x Profile: Verify the functionality of "enabling/disabling of Ignore EAPOL-START After Authentication" + Segmentation disabled
        author: rbaranwal
        Test Steps:
            1. Configure Dot1x Auth on appliance lan interface.
            2. Start wpa client on TG.
            3. Start ping traffic from tg
            4. Record connected time for authenticated station
            5. Se ignore EAPOL-start after authentication
            6. Start wpa client on TG
            7. Start ping traffic from TG
            8. Verify that nac station is authenticated and connected time is not changed.

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """


    def init(self):
        pass

    def test_tc23_nac_dot1x_auth_ignore_EAPOL_Start(self):
        self.configure_dot1x_auth(self.sp1, dot1x_prof="dot1x_prof")
        self.modify_dot1x_auth_profile(self.sp1, "dot1x_prof", ignore_eapolstart_after_auth=False)
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)
        new_connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']

        assert_true(connected_time != new_connected_time, "")

        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        self.modify_dot1x_auth_profile(self.sp1, "dot1x_prof", ignore_eapolstart_after_auth=True)
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)
        new_connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']

        assert_true(connected_time == new_connected_time,
                    "The station is reauthenticated even after ignore EAPOL start is enabled.")

    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

