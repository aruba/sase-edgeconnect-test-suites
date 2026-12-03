import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b4,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_overlay_cross_connect_primary_primary_ha_outbound,
    pytest.mark.skip()
]
class TestShaperAbsoluteMinBandwidthOverlayCrossConnectPrimaryPrimaryHaOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32460: Verify Absolute Min BW with bonded tunnel (Primary - Primary) cross connect enabled.  (HA mode) (Outbound Shaper)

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

    def getOtherBw(self):
        bw1 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.underlay_tunnels[0]['id'], "filter": "0"}, self.sps[0])
        bw2 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.underlay_tunnels[1]['id'], "filter": "0"}, self.sps[0])
        bw3 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.overlay_tunnel[0]['id'], "filter": "0"}, self.sps[0])
        return [bw1, bw2, bw3]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #2500
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #4500
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2]) #6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3]) #4500
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #2500

        #HA mode, BW efficiency = 50%, exp tc bw is half of its original
        self.exp_bw = [bw1/2, bw2/2, bw3/2, bw4/2, bw5/2, self.max_bw/2, self.max_bw/2, self.max_bw]

    def test_shaper_absolute_min_bandwidth_overlay_cross_connect_primary_primary_ha_outbound(self):
        self.configureDeployment()
        self.restoreOverlay()
        self.applyOverlayWithCrossConnect('ha')

        peer_name = self.sps[1]['name']
        self.underlay_tunnels = applianceGetBySp('tunnelAliases?limit=10&matchingAlias=%s' % peer_name, self.sps[0])
        self.overlay_tunnel = applianceGetBySp('bondedTunnels/aliases?limit=10&matchingAlias=%s' % peer_name, self.sps[0])

        self.systemVxoaShaperTemp()

    def restore(self):
        self.restoreOverlay()
        self.restoreDeployment()
