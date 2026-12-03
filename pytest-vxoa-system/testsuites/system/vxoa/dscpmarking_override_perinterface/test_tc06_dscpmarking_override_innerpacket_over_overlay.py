import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc06_dscpmarking_override_innerpacket_over_overlay
]
class TestDSCPMarking(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-59992: Testcase to Verify client to server packets (inner header) DSCP values are carried over and not overridden over overlay.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'
        self.client_dscp = 'af12'
        self.client_ecn_bit = '1'
        self.client_tosVal = '31'

    def test_tc06_dscpmarking_override_innerpacket_over_overlay(self):
        BIOdetail = {
            'name': "Catchall",
            'wanPorts': {
                "primary": ['1'],
                "backup": []
            },
            'boostTraffic': True,
            'wanDscp': self.existing_dscp,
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
        self.verifyTunnelStatus()
        time.sleep(120)

        self.AddDSCPOverride(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        capdata = self.PingandCaptureJson(tg=self.tg_server, pingwith_tos=self.client_tosVal, capture_int='eth1',
                                          capture_src=self.tg_client['datapath_ip'],
                                          capture_dst=self.tg_server['datapath_ip'], filter_icmp_len=916)
        exp_dscp_val = self.dscp_map[self.client_dscp]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val, self.client_ecn_bit)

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

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.deleteDSCPOverride()
        self.cleanupFiles()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
