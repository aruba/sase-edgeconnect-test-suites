import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc17_dscpmarking_override_label
]
class TestDSCPMarkingLabel(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60001: Testcase to Verify per interface DSCP marking for labels assigned to an interface.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'
        self.wan_label = self.all_wan_labels[0]

    def test_tc17_dscpmarking_override_label(self):
        self.enableSubnetSharing(self.sps)
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     "wanDscp": self.existing_dscp,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])
        self.verifyTunnelStatus()
        time.sleep(120)
        self.AddDSCPOverride(self.wan_label, self.existing_dscp, self.new_dscp, sp=self.sp1)
        capdata = self.PingandCaptureJson(filter_udp_len=1004)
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

        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     "wanDscp": self.existing_dscp,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])
        self.verifyTunnelStatus()
        time.sleep(120)
        self.AddMultipleDSCPOverride([self.wan_label, self.wan_label], ['af11', self.existing_dscp], ['cs6', self.new_dscp], [20,10])
        capdata = self.PingandCaptureJson(filter_udp_len=1004)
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
        self.stophping3(self.tg_client)



        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()