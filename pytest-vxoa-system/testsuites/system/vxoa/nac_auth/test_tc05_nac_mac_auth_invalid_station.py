import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc05_nac_mac_auth_invalid_station
]
class TestTC05NACMacAuthInvalidStation(SystemVxoaNACAuthTemp, TestCase):
    """
            VXOA-76755: Auth Type - mac: Verify that unwanted station is denied
                        and sdwan/internet/self-gen/self-destined packets are denied + segmentation disabled
            author: rbaranwal
            Test Steps:
                1. Configure enforcement policy to deny unwanted TG client
                2. Configure MAC Auth on appliance
                3. Send ping traffic to remote TG/Clearpass
                4. Verify nac station is not authenticated
                5. Verify flows on orch.
                6. Abort ping traffic
                7. Verify self-destined traffic is not allowed
                8. Verify self-generated traffic is not allowed
            Topology:

            Supported VXOA version: 9.5.4+
            Feature: NAC Authentication
            Keyword: NAC Authentication
            Category/Group: NAC Authentication
        """

    def init(self):
        pass

    def test_tc05_nac_mac_auth_invalid_station(self):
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

        self.verify_self_destined_traffic_unauthenticated(self.tg_client1, self.sp1)
        self.verify_self_generated_traffic_unauthenticated(self.sp1, self.tg_client1)

    def tearDown(self):
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':'))
        }
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

