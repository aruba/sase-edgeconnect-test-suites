import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b5,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_underlay_tunnel_outbound
]
class TestShaperAbsoluteMinBandwidthUnderlayTunnelOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32457: Verify Absolute Min BW with underlay tunnel (Outbound Shaper)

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
        self.deviation = 0.05
        self.deviation_for_all = 0.10

    def getOtherBw(self):
        tunnel_name = "%s_to_%s" % (self.sps[0]['name'], self.sps[1]['name'])
        bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": tunnel_name, "filter": "0"}, self.sps[0])
        return [bw]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #2500
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #4500
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2]) #6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3]) #4500
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, self.max_bw]

    def test_shaper_absolute_min_bandwidth_underlay_tunnel_outbound(self):
        self.disableBoost()
        self.createUnderlayTunnel()

        self.systemVxoaShaperTemp()

    def restore(self):
        deleteTunnel(self.spsessions)
        self.disableBoost(False)
