import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneTenFlowsFourTcsMaxBandwidthInBridgeMode
]
class TestShaperTrafficOneTenFlowsFourTcsMaxBandwidthInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3363:Shapper Traffic 1 interfaces - 10 flow to test Max Bandwidth,in bridge mode.
    4 flows 1 interface to test Max Bandwidth, but modify each traffic class to use 10 flows,
    tcpperf with -n 10 option,in bridge mode.
    author: jhuang
    """

    def init(self):
        self.apps = ['aol','t_120','pcanywhere','cvs']
        self.ports = [5191,1503,5631,2401]
        self.tc = [1,2,3,4]
        self.tcBw = [40,30,20,10]
        self.expBw = [40,30,20,10]
        self.routeMap = [
            [10, 'aol', 'tunnel tunnel_1', 'pass-through'],
            [20, 't_120', 'tunnel tunnel_1', 'pass-through'],
            [30, 'pcanywhere', 'tunnel tunnel_1', 'pass-through'],
            [40, 'cvs', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'aol', 1],
            [20, 't_120', 2],
            [30, 'pcanywhere', 3],
            [40, 'cvs', 4]
        ]
        self.flow_numbers = 10
        self.reboot_required = True

    def test_ShaperTrafficOneTenFlowsFourTcsMaxBandwidthInBridgeMode(self):
        self.systemVxoaShaperTrafficOne()