import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b5,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_passthrough_no_encap_tunnel_outbound
]
class TestShaperAbsoluteMinBandwidthPassthroughNoEncapTunnelOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32463: Verify Absolute Min BW with Passthrough no encap tunnel (Outbound Shaper)

    author: yizhang
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.min_bw_pc = [10, 20, 30, 20, 10]
        self.min_bw_abs = [2500, 4500, 5000, 4500, 2500]

    def getOtherBw(self):
        bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.tunnel_name, "filter": "0"}, self.sps[0])
        return [bw]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #2500
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #4500
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2]) #6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3]) #4500
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, self.max_bw]

    def test_shaper_absolute_min_bandwidth_passthrough_no_encap_tunnel_outbound(self):
        self.tunnel_name = self.createPasshthroughTunnel('no_encap')
        self.createRoutePolicy()

        self.systemVxoaShaperTemp()

    def restore(self):
        deleteRoutePolicies(self.spsessions[0])
        deleteTunnel(self.spsessions)
