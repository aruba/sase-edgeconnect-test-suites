import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc11_nac_mac_auth_invalid_station_vrf_default
]
class TestTC11NACMacAuthInvalidStationVrfDefault(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76761: Auth Type - mac: Verify that stations are allowed with segmentation enabled.
        author: rbaranwal
        Test Steps:
            1. Configure enforcement policy to deny unwanted TG client
            2. Enable Segmentation
            3. Configure MAC Auth on appliance lan interface
            4. Send ping traffic to remote TG/Clearpass
            5. Verify nac station is not authenticated
            6. Verify flows on orch.
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc11_nac_mac_auth_invalid_station_vrf_default(self):
        self.vrf_init()
        self.enable_vrf()
        self.step.genInfo("wait for 3 minutes for tunnels to come up")
        time.sleep(180)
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
        self.configure_mac_auth(self.sp1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(10)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                      eap_state="FAILURE2 (UNAUTHORIZED)",
                                      auth_type="MAC")

        self.verify_self_destined_traffic_unauthenticated(self.tg_client1, self.sp1)
        self.verify_self_generated_traffic_unauthenticated(self.sp1, self.tg_client1)
        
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
        self.delete_segments()
        self.disable_vrf()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

