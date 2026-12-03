import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc12_nac_mac_auth_max_auth_failure
]
class TestTC12NACMacAuthMaxAuthFailure(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76762: Auth Type - mac: Verify the functionality of "Max Authentication Failures"
        author: rbaranwal
        Test Steps:
            1. Configure enforcement policy to deny unwanted TG client
            3. Configure MAC Auth on appliance lan interface
            3. Configure Max Auth Failure and Quiet interval for mac auth profile
            4. Send ping traffic to remote TG/Clearpass
            5. Verify nac station is not authenticated for MaxAuthFailure times
            6. Clear the learned mac
            7. Send ping traffic to remote TG/Clearpass
            8. Verify nac station is not authenticated for MaxAuthFailure-1 times
            9. Configure enforcement policy to allow TG client
            10. Verify that client is successfully authenticated
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc12_nac_mac_auth_max_auth_failure(self):
        max_authentication = 3
        quiet_interval = 60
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
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        count_init = self.count_keyword_in_log_messages(self.sp1, err_msg)
        self.configure_mac_auth(self.sp1)
        self.modify_mac_auth_profile(self.sp1, "mac_auth_prof", max_auth_fails=max_authentication, quiet_period=quiet_interval)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(40)
        for i in range(int(max_authentication)):
            self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                          eap_state="FAILURE2 (UNAUTHORIZED)",
                                          auth_type="MAC")
            count = self.count_keyword_in_log_messages(self.sp1, err_msg)
            if count_init +1 != count:
                assert_true(False, "no authentication message sent in iteration: %s" % i)
            count_init = count
            time.sleep(quiet_interval)

        # Check for authentication suucessful in last authentrication try.
        self.abortPingTraffic(self.tg_client1)
        # Reset learned failed ARP/stations
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(20)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(20)
        for i in range(1, int(max_authentication)):
            self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                          eap_state="FAILURE2 (UNAUTHORIZED)",
                                          auth_type="MAC")
            if i == int(max_authentication) - 1:
                break
            time.sleep(quiet_interval)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':'))
        }
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        time.sleep(quiet_interval)

        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC")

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
