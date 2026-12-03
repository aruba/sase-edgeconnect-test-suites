import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc04_delete_dscpmarking_override_config_orch
]
class TestDeleteDSCPConfigOrch(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-59990: Testcase to Verify deleting the configuration through orchestrator and verify new flows.
    author: rbaranwal
    """
    def init(self):
        self.wan_int1 = self.dep_interfaces[0]
        self.wan_int2 = self.dep_interfaces[4]
        self.existing_dscp = 'af11'
        self.new_dscp1 = 'cs6'
        self.new_dscp2 = 'cs2'


    def test_tc04_delete_dscpmarking_override_config_orch(self):
        BIOdetail = {'name': "Catchall",
                     "useBackupOnBrownout": True, 'brownoutThresholds': {'loss': 1.0, 'jitter': 0, 'latency': 0},
                     'wanPorts': {"primary": ['1'], "backup": ['7']},
                     'boostTraffic': True,
                     "wanDscp": self.existing_dscp,
                     'bondingPolicy': 1,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])
        self.verifyTunnelsUpCount(self.allspsessions, max_tun=3, loops=60, passthroughinclude=False)
        self.AddMultipleDSCPOverride([self.wan_int1, self.wan_int2], [self.existing_dscp, self.existing_dscp],
                                     [self.new_dscp1, self.new_dscp2], [10, 20], sp=self.sp1)
        capdata = self.PingandCaptureJson(capture_int=self.wan_int1, filter_udp_len=1004)
        exp_dscp_val = self.dscp_map[self.new_dscp1]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Per Interface DSCP',
             'value': 'Yes'
             }
            ,
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Egress DSCP Values',
             'value': 'Multiple'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ol_tunnel
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.new_dscp1 + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
        self.stophping3(self.tg_client)

        self.deleteDSCPOverridefromOrch(priority='10', sp=self.sp1)

        capdata = self.PingandCaptureJson(capture_int=self.wan_int1, filter_udp_len=1004)
        exp_dscp_val = self.dscp_map[self.existing_dscp]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.deleteDSCPOverride()
        self.cleanupFiles()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
