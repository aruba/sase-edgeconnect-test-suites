import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.test_tc72_trusted_interface
]
class TestTC72TrustedInterface(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-xxxxx: Auth Type - Trusted: Verify that transit sd-wan packets, internet, self-destined and self generated
                    packets are not subjected to authentication lan interface
        author: rbaranwal
        Test Steps:
            1. Configure MAC Auth on appliance for lan interface lan1
            2. Send ping traffic from remote TG/Clearpass via lan0(trusted) interface
            3. Verify flows on orch.
            4. Abort ping traffic
            5. Verify self-destined traffic is allowed
            6. Verify self-generated traffic is allowed
            7. Verify internet traffic is allowed
            8. Configure Dot1x Auth on appliance for lan interface lan1
            9. Send ping traffic from remote TG/Clearpass via lan0(trusted) interface
            10. Verify flows on orch.
            11. Abort ping traffic
            12. Verify self-destined traffic is allowed
            13. Verify self-generated traffic is allowed
            14. Verify internet traffic is allowed
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC
        Keyword: NAC Authentication
        Category/Group: NAC
    """

    def init(self):
        pass

    def test_tc72_trusted_interface(self):
        self.configure_mac_auth(self.sp1, apply_interface=self.nac_interfaces[2])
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
        self.verify_self_destined_traffic_authenticated(self.tg_client1, self.sp1)
        self.verify_self_generated_traffic_authenticated(self.sp1, self.tg_client1)

        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        self.configure_dot1x_auth(self.sp1, apply_interface=self.nac_interfaces[2])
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
        self.verify_self_destined_traffic_authenticated(self.tg_client1, self.sp1)
        self.verify_self_generated_traffic_authenticated(self.sp1, self.tg_client1)

    def tearDown(self):
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
