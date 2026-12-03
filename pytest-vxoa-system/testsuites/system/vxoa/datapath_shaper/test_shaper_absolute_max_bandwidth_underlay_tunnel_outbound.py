import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_max_bandwidth_underlay_tunnel_outbound
]
class TestShaperAbsoluteMaxBandwidthUnderlayTunnelOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32517: Verify Absolute Max BW with underlay tunnel (Outbound Shaper)

    author: yizhang
    """
    """
    Enhancement VXOA-22013: Shaper is allocating more than min% BW to higher priority traffic classes when using tunnel
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '1', '1', '1', '1']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]

    def getOtherBw(self):
        tunnel_name = "%s_to_%s" % (self.sps[0]['name'], self.sps[1]['name'])
        bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": tunnel_name, "filter": "0"}, self.sps[0])
        return [bw]

    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0]) #3500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1]) #3500
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2]) #2000
        bw4 = min(self.max_bw * self.max_bw_pc[3] / 100, self.max_bw_abs[3]) #2000
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4]) #2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, bw1+bw2+bw3+bw4+bw5]

    def test_shaper_absolute_max_bandwidth_underlay_tunnel_outbound(self):
        self.disableBoost()
        self.createUnderlayTunnel()

        self.systemVxoaShaperTemp()

    def restore(self):
        deleteTunnel(self.spsessions)
        self.disableBoost(False)
