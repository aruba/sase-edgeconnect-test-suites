import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneTenFlowsMaxBandwidthInBridgeMode
]
class TestShaperTrafficOneTenFlowsMaxBandwidthInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3286:Shapper Traffic 1 interface - 10 Traffic Class 10 flows max BWs summ to 100%, in bridge mode
    10 Traffic Class, 10 flows at various max BWs summ to 100%,in bridge mode,
    stats traffic-class for the 10 percent BW allocation and tcpperf Effective recieve rate.
    author: jhuang
    """

    def init(self):
        self.apps = ['aol','t_120','pcanywhere','cvs','3par','celera','ftps','fcip','isns','oracle']
        self.ports = [5191,1503,5631,2401,5781,5085,989,3225,3205,1521]
        self.tc = [1,2,3,4,5,6,7,8,9,10]
        self.tcName = ['default','real-time','interactive','best-effort','TC1','TC2','TC3','TC4','TC5','TC6']
        self.tcBw = [10,10,10,10,10,10,10,10,10,10]
        self.expBw = [10,10,10,10,10,10,10,10,10,10]
        self.routeMap = [
            [10, 'aol', 'tunnel tunnel_1', 'pass-through'],
            [20, 't_120', 'tunnel tunnel_1', 'pass-through'],
            [30, 'pcanywhere', 'tunnel tunnel_1', 'pass-through'],
            [40, 'cvs', 'tunnel tunnel_1', 'pass-through'],
            [50, '3par', 'tunnel tunnel_1', 'pass-through'],
            [60, 'celera', 'tunnel tunnel_1', 'pass-through'],
            [70, 'ftps', 'tunnel tunnel_1', 'pass-through'],
            [80, 'fcip', 'tunnel tunnel_1', 'pass-through'],
            [90, 'isns', 'tunnel tunnel_1', 'pass-through'],
            [100, 'oracle', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'aol', 1],
            [20, 't_120', 2],
            [30, 'pcanywhere', 3],
            [40, 'cvs', 4],
            [50, '3par', 5],
            [60, 'celera', 6],
            [70, 'ftps', 7],
            [80, 'fcip', 8],
            [90, 'isns', 9],
            [100, 'oracle', 10]
        ]
        self.reboot_required = True

    def test_ShaperTrafficOneTenFlowsMaxBandwidthInBridgeMode(self):
        self.systemVxoaShaperTrafficOne()