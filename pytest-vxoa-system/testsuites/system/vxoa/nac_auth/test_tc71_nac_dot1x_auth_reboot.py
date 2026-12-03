import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc71_nac_dot1x_auth_reboot
]
class TestTC71NACDot1xAthReboot(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-xxxxx:
        author: rbaranwal
        Test Steps:

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC
        Keyword: NAC Authentication
        Category/Group: NAC
    """

    def init(self):
        pass

    def test_tc71_nac_dot1x_auth_reboot(self):
        self.configure_dot1x_auth(self.sp1)
        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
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
        self.rebootAppliance(self.spsession[self.sp1['name']])
        self.step.genInfo("Wait for tunnels to be established")
        time.sleep(120)
        self.wpa_dot1x_auth_request(self.tg_client1)
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="802.1x")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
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

    def tearDown(self):
        self.remove_nac_config(self.sp1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.abortPingTraffic(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])


