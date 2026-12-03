import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc02_dscpmarking_override_orch
]
class TestDSCPMarkingOrch(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-59988: Testcase to Verify DSCP Marking override configuration can be done through orchestrator.
    Testcase to Verify modifying the configuration by changing priority, wan interface, Existing and new DSCP values and comments though orchestrator with traffic.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'
        self.existing_tosVal = '28'

    def test_tc02_dscpmarking_override_orch(self):
        BIOdetail = {
            'name': "Catchall",
            'wanPorts': {
                "primary": ['1'],
                "backup": []
            },
            'boostTraffic': True,
            'wanDscp': 'trust-lan',
            'zoneId': 0,
            'overlayFallbackOption': '1',
            'internetPolicy': {
                'policyList': ['backhaul_via_overlay', 'local_breakout'],
                'localBreakout': {'primary': ['2'], "backup": []}},
            'match': {
                'overlayAcl': "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
            }
        }
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])
        self.verifyTunnelsUpCount(self.allspsessions, max_tun=2, loops=60, passthroughinclude=False)

        self.AddDSCPOverridefromOrch(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        capdata = self.PingandCaptureJson(pingwith_tos=self.existing_tosVal, filter_udp_len=1004)
        exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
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
            'value': self.new_dscp + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details))
        self.stophping3(self.tg_client)

        # Change configured priority, existing and new dscp values to a different value
        self.existing_dscp = 'cs2'
        self.new_dscp = 'af12'
        new_tosVal = '40'

        self.AddMultipleDSCPOverridefromOrch([self.wan_int, self.wan_int], ['af11', self.existing_dscp], ['cs6', self.new_dscp], [20, 10], sp=self.sp1)

        capdata = self.PingandCaptureJson(pingwith_tos=new_tosVal, filter_udp_len=1004)
        exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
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
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.new_dscp + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details))

        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.cleanupFiles()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()









