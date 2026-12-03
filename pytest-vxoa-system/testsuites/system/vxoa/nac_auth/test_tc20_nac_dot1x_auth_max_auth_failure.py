import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc20_nac_dot1x_auth_max_auth_failure
]
class TestTC20NACDot1xAuthMaxAuthFailure(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76805: Dot1x Profile: Verify the functionality of "Max Authentication Failures" + Segmentation disabled

        author: rbaranwal
        Test Steps:
            1. Configure Dot1x Auth on appliance lan interface.
            2. Configure Max Auth failure and quiet period on dot1x profile.
            3. Start wpa client with failure config on TG
            4. Verify nac station is not authenticated
            5. Check for count of auth failure log message for max auth failure times, after quire preiod every time

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc20_nac_dot1x_auth_max_auth_failure(self):
        max_auth_failure = 3
        quiet_interval = 60
        count_init = self.count_keyword_in_log_messages(self.sp1, "HELD state, authentication failed")
        self.configure_dot1x_auth(self.sp1, dot1x_prof="dot1x_prof")
        self.modify_dot1x_auth_profile(self.sp1, "dot1x_prof", max_auth_fails=max_auth_failure,
                                     quiet_period=quiet_interval)
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf")
        time.sleep(40)
        for i in range(int(max_auth_failure)):
            self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                          eap_state="FAILURE2 (UNAUTHORIZED)",
                                          auth_type="802.1x")
            count = self.count_keyword_in_log_messages(self.sp1, "HELD state, authentication failed")
            if count_init +1 != count:
                assert_true(False, "no authentication message sent")
            count_init = count
            time.sleep(quiet_interval)


    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

