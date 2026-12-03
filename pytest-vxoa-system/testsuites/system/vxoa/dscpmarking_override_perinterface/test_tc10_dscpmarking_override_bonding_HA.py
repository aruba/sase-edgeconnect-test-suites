import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc10_dscpmarking_override_bonding_HA
]
class TestDSCPMarkingBondingHA(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-59996: Testcase to Verify per interface DSCP marking takes precedence with HA bonding policy with flow changes
    between multiple underlay tunnels.
    author: rbaranwal
    """

    def init(self):
        self.wan_int1 = self.dep_interfaces[0]
        self.wan_int2 = self.dep_interfaces[4]
        self.existing_dscp = 'af11'
        self.new_dscp1 = 'cs6'
        self.new_dscp2 = 'cs2'

    def test_tc10_dscpmarking_override_bonding_HA(self):
        self.enableSubnetSharing(self.sps)
        BIOdetail = {'name': "Catchall",
                     "useBackupOnBrownout": True, 'brownoutThresholds': {'loss': 0.0, 'jitter': 0, 'latency': 0},
                     'wanPorts': {"primary": ['1', '7'], "backup": []},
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
        self.createDelayLoss(self.wanemsession, enable_delay=True, delay=40, interfaces=['eth3'], using_kwanem=True)
        #cfgWanDelayLoss(self.wanemsession, "4000 4000 0 0", "4000 4000 10 40")
        capdata = self.PingandCaptureJson(capture_int=self.wan_int1, filter_udp_len=1004)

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
        #self.stophping3(self.tg_client)
        self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay=0, interfaces=['eth3'],
                             using_kwanem=True)
        self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay=40, interfaces=['eth1'],
                             using_kwanem=True)
        time.sleep(30)
        #cfgWanDelayLoss(self.wanemsession, "4000 4000 10 40", "4000 4000 0 0")
        capdata = self.PingandCaptureJson(capture_int=self.wan_int2, capture_src=self.src_ip2, capture_dst=self.dst_ip2, filter_udp_len=1004, starthping3=False)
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
            'value': self.new_dscp2 + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay=0, interfaces=['eth1'],
                             using_kwanem=True)
        self.stophping3(self.tg_client)
        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.deleteDSCPOverride()
        self.cleanupFiles()
        cfgWanDelayLoss(self.wanemsession, "4000 4000 0 0", "4000 4000 0 0")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()









