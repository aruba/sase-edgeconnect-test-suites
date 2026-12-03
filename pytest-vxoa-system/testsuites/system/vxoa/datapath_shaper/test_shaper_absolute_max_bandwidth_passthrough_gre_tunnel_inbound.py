import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b3,
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_max_bandwidth_passthrough_gre_tunnel_inbound
]
class TestShaperAbsoluteMaxBandwidthPassthroughGreTunnelInbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32534: Verify Absolute Max BW with Passthrough GRE tunnel (Inbound Shaper)

    author: yizhang
    """
    def init(self):
        self.direction = 'inbound'
        self.protocol = 'tcp'
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]

    def getOtherBw(self):
        bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.tunnel_name, "filter": "0"}, self.sps[0])
        return [bw]

    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0])  # 3500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1])  # 3000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2])  # 2000
        bw4 = min(self.max_bw * self.max_bw_pc[3] / 100, self.max_bw_abs[3])  # 2000
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4])  # 2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, bw1+bw2+bw3+bw4+bw5]

    def test_shaper_absolute_max_bandwidth_passthrough_gre_tunnel_inbound(self):
        self.tunnel_name = self.createPasshthroughTunnel('gre_ip')
        self.createRoutePolicy()

        self.systemVxoaShaperTemp()

    def restore(self):
        deleteRoutePolicies(self.spsessions[0])
        deleteTunnel(self.spsessions)
