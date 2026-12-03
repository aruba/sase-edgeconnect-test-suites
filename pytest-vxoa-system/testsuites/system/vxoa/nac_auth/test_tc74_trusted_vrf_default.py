import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc74_trusted_vrf_default
]
class TestTC74TrustedVrfDefault(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76758: Auth Type - mac: Verify that stations are allowed with segmentation enabled.
        author: rbaranwal
        Test Steps:
            1. Enable Segmentation
            2. Configure MAC Auth on appliance lan interface
            3. Send ping traffic to remote TG/Clearpass
            4. Verify nac station is authenticated
            5. Verify flows on orch.
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc74_trusted_vrf_default(self):
        self.vrf_init()
        self.enable_vrf()
        self.step.genInfo("wait for 3 minutes for tunnels to come up")
        time.sleep(180)
        self.configure_mac_auth(self.sp1, apply_interface="lan1")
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
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

        self.configure_dot1x_auth(self.sp1, apply_interface="lan1")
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
        self.abortPingTraffic(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.delete_segments()
        self.disable_vrf()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

