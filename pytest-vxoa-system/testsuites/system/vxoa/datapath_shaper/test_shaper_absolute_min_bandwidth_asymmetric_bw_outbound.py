import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b4,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_asymmetric_bw_outbound
]
class TestShaperAbsoluteMinBandwidthAsymmetricBwOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-47675: Verify Absolute Min BW with asymmetric BW on interface. (Outbound Shaper)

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
        self.min_bw_pc = [10, 20, 30, 20, 10]
        self.min_bw_abs = [2500, 4500, 5000, 4500, 2500]

    def getOtherBw(self):
        bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.tunnel_name, "filter": "0"}, self.sps[0])
        return [bw]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #2500
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #4500
        bw3 = self.interface_max_bw - bw1 - bw2 #3000
        bw4 = 0 #0
        bw5 = 0 #0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, self.interface_max_bw]

    def test_shaper_absolute_min_bandwidth_asymmetric_bw_outbound(self):
        self.tunnel_name = self.createPasshthroughTunnel('no_encap')
        self.createRoutePolicy()

        self.systemVxoaShaperTemp()

    def restore(self):
        self.interface_max_bw = self.max_bw
        deleteRoutePolicies(self.spsessions[0])
        deleteTunnel(self.spsessions)


