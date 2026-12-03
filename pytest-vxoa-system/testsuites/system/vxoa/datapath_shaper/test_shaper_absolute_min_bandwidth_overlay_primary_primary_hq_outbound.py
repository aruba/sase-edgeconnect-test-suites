import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b5,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_overlay_primary_primary_hq_outbound
]
class TestShaperAbsoluteMinBandwidthOverlayPrimaryPrimaryHqOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-47578: Verify Absolute Min BW with bonded tunnel (Primary - Primary)  (HQ mode) (Outbound Shaper)

    author: yizhang
    """
    """
    Enhancement VXOA-22013: Shaper is allocating more than min% BW to higher priority traffic classes when using tunnel
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '1', '1', '1', '1']
        self.min_bw_pc = [10, 20, 30, 20, 10]
        self.min_bw_abs = [2500, 4500, 5000, 4500, 2500]
        self.deviation = float(self.drive_data['deviation'][1]) #HQ mode, bw efficiency > 80%, will need a larger deviation

    def getOtherBw(self):
        bw1 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.overlay_tunnel[0]['id'], "filter": "0"}, self.sps[0])
        return [bw1]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #2500
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #4500
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2]) #6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3]) #4500
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, self.max_bw]

    def test_shaper_absolute_min_bandwidth_overlay_primary_primary_hq_outbound(self):
        self.restoreOverlay()
        self.applyOverlay('hq')

        peer_name = self.sps[1]['name']
        self.underlay_tunnels = applianceGetBySp('tunnelAliases?limit=10&matchingAlias=%s' % peer_name, self.sps[0])
        self.overlay_tunnel = applianceGetBySp('bondedTunnels/aliases?limit=10&matchingAlias=%s' % peer_name, self.sps[0])

        self.addLatencyAndLoss()

        self.systemVxoaShaperTemp()

    def restore(self):
        self.restoreOverlay()
