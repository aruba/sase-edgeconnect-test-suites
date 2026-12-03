import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b2,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_max_bandwidth_overlay_cross_connect_primary_primary_ha_inbound,
    pytest.mark.skip()
]
class TestShaperAbsoluteMaxBandwidthOverlayCrossConnectPrimaryPrimaryHaInbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32532: Verify Absolute Max BW with bonded tunnel (Primary - Primary) cross connect enabled.  (HA mode) (Inbound Shaper)

    author: yizhang
    """
    def init(self):
        self.direction = 'inbound'
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '1', '1', '1', '1']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]
        self.deviation_for_all = 0.10

    def getOtherBw(self):
        bw1 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.overlay_tunnel[0]['id'], "filter": "0"}, self.sps[0])
        return [bw1]

    def getExpBW(self):
        #Traffic will be shaped by outbound shaper in remote appliance first, self.max_bw/5 for each TC
        #Then come to the inbound shaper in local appliance
        bw_for_tc = self.max_bw/5
        bw1 = bw_for_tc  # 4000
        bw2 = bw_for_tc  # 4000
        bw3 = bw_for_tc  # 4000
        bw4 = bw_for_tc  # 4000
        bw5 = bw_for_tc  # 4000

        #HA mode, BW efficiency = 50%, exp tc bw is half of its original
        self.exp_bw = [bw1/2, bw2/2, bw3/2, bw4/2, bw5/2, self.max_bw/2]

    def test_shaper_absolute_max_bandwidth_overlay_cross_connect_primary_primary_ha_inbound(self):
        self.configureDeployment()
        self.restoreOverlay()
        self.applyOverlayWithCrossConnect('ha')

        peer_name = self.sps[1]['name']
        self.overlay_tunnel = applianceGetBySp('bondedTunnels/aliases?limit=10&matchingAlias=%s' % peer_name, self.sps[0])

        self.systemVxoaShaperTemp()

    def restore(self):
        self.restoreOverlay()
        self.restoreDeployment()
