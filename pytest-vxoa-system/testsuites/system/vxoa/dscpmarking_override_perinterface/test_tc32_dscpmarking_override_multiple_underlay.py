import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc32_dscpmarking_override_multiple_underlay
]
class TestDSCPMarkingMultipleUnderlay(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60014: Testcase to Verify per interface DSCP marking for ECN/ECT bits set from client/server over SDWAN with multiple underlay tunnels
    author: rbaranwal
    """

    def init(self):
        self.wan_int1 = 'wan0'
        self.wan_int2 = 'wan1'
        self.existing_dscp = 'af11'
        self.new_dscp1 = 'cs6'
        self.new_dscp2 = 'cs2'
        self.ecn_tosValmap_for_af11 = [('0', '28'), ('1', '29'), ('2', '2A'), ('3', '2B')]
        self.primary_udl_tunnel = 'to_autovrf7-ecvb_MPLS1-MPLS1'
        self.backup_udl_tunnel = 'to_autovrf7-ecvb_MPLS2-MPLS2'

    def test_tc32_dscpmarking_override_multiple_underlay(self):
        self.enableSubnetSharing(self.sps)
        BIOdetail = {'name': "Catchall",
                     "useBackupOnBrownout": True, 'brownoutThresholds': {'loss': 1.0, 'jitter': 0, 'latency': 0},
                     'wanPorts': {"primary": ['1'], "backup": ['7']},
                     'boostTraffic': True,
                     "wanDscp": 'trust-lan',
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
        dscp_override_data = {
            self.wan_int1: [{
                "priority": 10,
                "fromDscp": self.existing_dscp,
                "toDscp": self.new_dscp1,
                "enable": True,
                "comment": "",
                "ifname": self.wan_int1
            }],
            self.wan_int2: [{
                "priority": 20,
                "fromDscp": self.existing_dscp,
                "toDscp": self.new_dscp2,
                "enable": True,
                "comment": "",
                "ifname": self.wan_int2
            }]
        }
        appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_override_data, self.sp1)
        for ecn_bit, existing_tosVal in self.ecn_tosValmap_for_af11:
            capdata = self.PingandCaptureJson(pingwith_tos=existing_tosVal, capture_int=self.wan_int1, filter_udp_len=1004)
            exp_dscp_val = self.dscp_map[self.new_dscp1]['decimal']
            self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)
            self.verifyTunnelTraffic(True)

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
                 'value': 'to_autovrf7-ecvb_Catchall'
                 }
            ]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'], sp=self.sp1, port=0,
                                              multiple_details=True, expected_flow_details=expected_flow_details))
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'QoS',
                'flow_field': 'WAN RX DSCP',
                'value': self.new_dscp1 + " (ecn:%s)" % ecn_bit
            }]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sp2, port=0, multiple_details=True, expected_flow_details=expected_flow_details))

            self.stophping3(self.tg_client)

        #self.shutdownWanemInterface()
        cfgWanDelayLoss(self.wanemsession, "4000 4000 0 40", "4000 4000 0 0")
        for ecn_bit, existing_tosVal in self.ecn_tosValmap_for_af11:
            capdata = self.PingandCaptureJson(pingwith_tos=existing_tosVal, capture_int=self.wan_int2, capture_src=self.src_ip2, capture_dst=self.dst_ip2, filter_udp_len=1004)
            exp_dscp_val = self.dscp_map[self.new_dscp2]['decimal']
            self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)
            self.verifyTunnelTraffic(False)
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
                 'value': 'to_autovrf7-ecvb_Catchall'
                 }
            ]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sp1, port=0,
                                              multiple_details=True, expected_flow_details=expected_flow_details))
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'QoS',
                'flow_field': 'WAN RX DSCP',
                'value': self.new_dscp2 + " (ecn:%s)" % ecn_bit
            }]
            assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sp2, port=0, multiple_details=True,
                                              expected_flow_details=expected_flow_details))
            self.stophping3(self.tg_client)


        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        #self.upWanemInterface()
        cfgWanDelayLoss(self.wanemsession, "4000 4000 0 0", "4000 4000 0 0")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()