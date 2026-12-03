import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc13_nac_mac_auth_reauthentication
]
class TestTC13NACMacAuthReAuthentication(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76763: Auth Type - mac: Verify the functionality of "Max Authentication Failures"
        author: rbaranwal
        Test Steps:

            1. Configure MAC Auth on appliance lan interface
            2. Enable Re-Auth and configure reauth interval for mac auth profile
            3. Send ping traffic to remote TG/Clearpass
            4. Verify connected time for nac station
            5. Configure enforcement policy to deny unwanted TG client
            6. Verify auth retry happens for max reauth count
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc13_nac_mac_auth_reauthentication(self):
        reauth = True
        reauth_period = 60
        reauth_max = 3
        quiet_period = 60
        err_msg = "%s ifname:lan0 - HELD state, authentication failed" % self.mac_addresses[0]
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

        self.configure_mac_auth(self.sp1)
        self.modify_mac_auth_profile(self.sp1, "mac_auth_prof", reauth=reauth, reauth_period=reauth_period,
                             reauth_max=reauth_max, quiet_period=quiet_period)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(20)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC")
        connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        for i in range(3):
            time.sleep(int(reauth_period))
            new_connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
            assert_not_equal(connected_time, new_connected_time, "Connected time did not get updated, reauthentication did not happen")
            connected_time = new_connected_time


        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        count_init = self.count_keyword_in_log_messages(self.sp1, err_msg)
        for i in range(int(reauth_max)):
            time.sleep(int(quiet_period) + 5)
            self.step.genInfo("Verifying max auth retry %s/%s" % (i+1, reauth_max))
            self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                          eap_state="FAILURE2 (UNAUTHORIZED)",
                                          auth_type="MAC")
            count = self.count_keyword_in_log_messages(self.sp1, err_msg)
            if count_init == count:
                assert_true(False, "no authentication fail log message seen for max auth retry %s/%s" % (i+1, reauth_max))
            count_init = count


    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':'))
        }
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

