import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc22_nac_dot1x_auth_reauthentication
]
class TestTC22NACDot1xAuthReauthentication(SystemVxoaNACAuthTemp, TestCase):

    def init(self):
        pass

    def test_tc22_nac_dot1x_auth_reauthentication(self):
        reauth = True
        max_reauth = 5
        reauth_interval = 60
        quiet_interval = 60

        self.configure_dot1x_auth(self.sp1, dot1x_prof="dot1x_prof")
        self.modify_dot1x_auth_profile(self.sp1, "dot1x_prof", reauth=reauth, reauth_max=max_reauth, reauth_period=reauth_interval,
                                  quiet_period= quiet_interval)
        self.wpa_dot1x_auth_request(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        for i in range(3):
            time.sleep(int(reauth_interval) + 5)
            new_connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
            assert_not_equal(connected_time, new_connected_time, "Connected time did not get updated, reauthentication did not happen")
            connected_time = new_connected_time

        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        count_init = self.count_keyword_in_log_messages(self.sp1, "HELD state, authentication failed")
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant.conf")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": 'sqa_auto_user',
            "value": 'sqa_auto_user3'
        }
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_Dot1x_Policy_2", self.rule_data)
        #time.sleep(int(quiet_interval))
        for i in range(int(max_reauth)):
            time.sleep(int(quiet_interval))
            self.step.genInfo("Verifying max auth retry %s/%s" % (i+1, max_reauth))
            self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_fail.conf")
            self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                          eap_state="FAILURE2 (UNAUTHORIZED)",
                                          auth_type="802.1x")
            count = self.count_keyword_in_log_messages(self.sp1, "HELD state, authentication failed")
            if count_init + 1 != count:
                assert_true(False, "no authentication fail log message seen for max auth retry %s/%s" % (i+1, max_reauth))
            count_init = count

        time.sleep(quiet_interval*2)
        count = self.count_keyword_in_log_messages(self.sp1, "HELD state, authentication failed")
        assert_true(count_init == count)



    def tearDown(self):
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": 'sqa_auto_user3',
            "value": 'sqa_auto_user'
        }
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_Dot1x_Policy_2", self.rule_data)
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
