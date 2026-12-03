import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc24_nac_dot1x_auth_EAPOL_Logoff
]
class TestTC24NACDot1xAuthEAPOLLogoff(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76808: Dot1x Profile: Verify the functionality of "enabling/disabling of Handle EAPOL-Logoff" + Segmentation disabled
        author: rbaranwal
        Test Steps:
            1. Configure Dot1x Auth on appliance lan interface.
            2. Start wpa client on TG.
            3. Start ping traffic from tg
            4. Verify nac station is authenticated
            5. Set ignore EAPOL-logoff after authentication
            6. Send EAPOL logoff packet
            7. Verify that nac station is still authenticated

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc24_nac_dot1x_auth_EAPOL_Logoff(self):
        self.configure_dot1x_auth(self.sp1, dot1x_prof="dot1x_prof")
        self.modify_dot1x_auth_profile(self.sp1, "dot1x_prof", eapol_logoff=False)
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        self.tg_client1['tgsess'].execute("wpa_cli -i eth1 logoff")
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        self.modify_dot1x_auth_profile(self.sp1, "dot1x_prof", eapol_logoff=True)
        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        self.tg_client1['tgsess'].execute("wpa_cli -i eth1 logoff")
        time.sleep(60)
        all_status = self.get_nac_status(self.sp1)
        for id in all_status['nacStatus']:
            status = all_status["nacStatus"][id]
            if status["macAddr"] == self.mac_addresses[0]:
                assert_true(False, "mac address %s still present in nac status output")


    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

