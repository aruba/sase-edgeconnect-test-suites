import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_max_bandwidth_asymmetric_bw_outbound
]
class TestShaperAbsoluteMaxBandwidthAsymmetricBwOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32526: Verify Absolute Max BW with asymmetric BW on interface. (Outbound Shaper)

    author: yizhang
    """
    """
    TCP flows go to default pt in wan0 shaper; it's not shaped to interface bw (10M), 
    it's shaped to total passthrough bw (20M on the wan0 shaper page). The reason is, 
    default pt tunnel is not tied to any interface. UDP flows go to interface pt tunnel 
    in wan0 shaper; it's shaped to interface bw (10M) because this tunnel is tied to 
    interface wan0. Hope this helps clarify things.
    """
    def init(self):
        self.max_bw = 20000
        self.interface_max_bw = 10000
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]

    def getOtherBw(self):
        bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.tunnel_name, "filter": "0"}, self.sps[0])
        return [bw]

    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0]) #3500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1]) #3000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2]) #2000
        bw4 = self.interface_max_bw - bw1 - bw2 -bw3 #1500
        bw5 = 0 #0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, self.interface_max_bw]

    def test_shaper_absolute_max_bandwidth_asymmetric_bw_outbound(self):
        self.tunnel_name = self.createPasshthroughTunnel('no_encap')
        self.createRoutePolicy()

        self.systemVxoaShaperTemp()

    def restore(self):
        self.interface_max_bw = self.max_bw
        deleteRoutePolicies(self.spsessions[0])
        deleteTunnel(self.spsessions)