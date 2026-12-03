import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc01_nac_mac_auth
]
class TestTC01NACMacAuth(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76752: Auth Type - mac: Verify that valid station is authenticated
                    and sdwan/internet/self-gen/self-destined packets are allowed + segmentation disabled
        author: rbaranwal
        Test Steps:
            1. Configure MAC Auth on appliance
            2. Send ping traffic to remote TG/Clearpass
            3. Verify nac station is authenticated
            4. Verify flows on orch.
            5. Abort ping traffic
            6. Verify self-destined traffic is allowed
            7. Verify self-generated traffic is allowed
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC
        Keyword: NAC Authentication
        Category/Group: NAC
    """

    def init(self):
        pass

    def test_tc01_nac_mac_auth(self):
        self.configure_mac_auth(self.sp1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC")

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
        self.verify_self_destined_traffic_authenticated(self.tg_client1, self.sp1)
        self.verify_self_generated_traffic_authenticated(self.sp1, self.tg_client1)

    def tearDown(self):
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])


