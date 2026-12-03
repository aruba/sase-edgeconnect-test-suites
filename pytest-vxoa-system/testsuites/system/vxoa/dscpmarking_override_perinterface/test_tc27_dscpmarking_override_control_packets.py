import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc27_dscpmarking_override_control_packets
]
class TestDSCPMarkingControlPackets(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60011: Testcase to Verify per interface DSCP marking for Control traffic (FEC, Parity).
    author: rbaranwal
    """

    def init(self):
        self.wan_int1 = 'wan0'
        self.wan_int2 = 'wan1'
        self.existing_dscp = 'af11'
        self.existing_tosval = '28'
        self.new_dscp1 = 'cs6'
        self.new_dscp2 = 'cs2'
        self.primary_udl_tunnel = 'to_autovrf7-ecvb_MPLS1-MPLS1'
        self.backup_udl_tunnel = 'to_autovrf7-ecvb_MPLS2-MPLS2'

    def test_tc27_dscpmarking_override_control_packets(self):

        BIOdetail = {'name': "Catchall",
                     "useBackupOnBrownout": True, 'brownoutThresholds': {'loss': 30.0, 'jitter': 0, 'latency': 0},
                     'wanPorts': {"primary": ['1', '7'], "backup": []},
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
        self.createDelayLoss(self.wanemsession, enable_delay=True, delay=40, interfaces=['eth3'], using_kwanem=True)
        time.sleep(60)
        capdata = self.PingandCaptureJson(pingwith_tos=self.existing_tosval, capture_int=self.wan_int1, filter_udp_len=1004)
        exp_dscp_val = self.dscp_map[self.new_dscp1]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)
        self.verifyTunnelTraffic(True)

        tcpdumpfile1 = self.startPacketCapture(self.sp1, capture_int=self.wan_int2, src_ip=self.src_ip, dst_ip=self.dst_ip)
        time.sleep(30)
        self.stopPacketCapture(self.sp1)
        self.scp_file_from_appliance_to_tg(self.sp1, tcpdumpfile1, self.tg_client, self.tdumpfile)
        capdata = self.convert_pcap_to_json_on_tg(self.tg_client, self.tdumpfile)
        #capdata = json.loads(jsondata)
        exp_dscp_val = self.dscp_map[self.new_dscp2]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        self.stophping3(self.tg_client)
        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.createDelayLoss(self.wanemsession, enable_delay=True, delay=0, interfaces=['eth3'], using_kwanem=True)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()