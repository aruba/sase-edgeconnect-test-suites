import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc76_dot1x_auth_ttls
]
class TestTC76Dot1xAuthTTLS(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76764: Auth Type - Dot1x: Verify that valid station is authenticated
                    and sdwan/internet/self-gen/self-destined packets are allowed + segmentation disabled
        author: rbaranwal
        Test Steps:
            1. Configure Dot1x Profile on appliance
            2. Send ping traffic to remote TG/Clearpass
            3. Verify nac station is not authenticated
            4. Verify flows on orch.
            5. Abort ping traffic
            6. Start wpa client on TG.
            7. Send ping traffic to remote TG/Clearpass
            8. Verify nac station is authenticated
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

    def test_tc76_dot1x_auth_ttls(self):
        self.configure_dot1x_auth(self.sp1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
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
        self.abortPingTraffic(self.tg_client1)
        self.verify_self_destined_traffic_unauthenticated(self.tg_client1, self.sp1)
        self.verify_self_generated_traffic_unauthenticated(self.sp1, self.tg_client1)
        # Authenticate interface with wpa client from TG.
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_ttls.conf")
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="802.1x")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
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
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        time.sleep(10)
        self.wpa_dot1x_auth_request(self.tg_client1, conf_fp="/etc/wpa_supplicant/wpa_supplicant_ttls_fail.conf")

        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                      eap_state="FAILURE2 (UNAUTHORIZED)",
                                      auth_type="802.1x")

        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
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
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)
        cmd = "killall ping"
        applianceCliToShell(self.spsession[self.sp1['name']])
        self.spsession[self.sp1['name']].execute(cmd)
        applianceShellToCli(self.spsession[self.sp1['name']])
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

