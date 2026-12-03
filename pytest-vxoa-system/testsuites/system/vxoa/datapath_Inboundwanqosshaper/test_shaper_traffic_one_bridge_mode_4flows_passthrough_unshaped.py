import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneFourFlowsPassthroughUnshapedInBridgeMode
]
class TestShaperTrafficOneFourFlowsPassthroughUnshapedInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3282:Shapper Traffic 1 interfaces - 4 flows passthrough unshaped,in bridge mode.
    4 flows 1 interface passthrough unshaped in bridge mode, stats traffic-class for the BW allocation and
    tcpperf Effective recieve rate does not get modified and all flows are the same.
    author: jhuang
    """

    def init(self):
        self.apps = ['aol', 't_120', 'pcanywhere', 'cvs']
        self.ports = [5191, 1503, 5631, 2401]
        self.tc = [1, 2, 3, 4]
        self.tcBw = [30, 30, 20, 20]
        self.expBw = [100, 100, 100, 100]
        self.routeMap = [
            [10, 'aol', 'pass-through unshaped', ''],
            [20, 't_120', 'pass-through unshaped', ''],
            [30, 'pcanywhere', 'pass-through unshaped', ''],
            [40, 'cvs', 'pass-through unshaped', '']
        ]
        self.qosMap = [
            [10, 'aol', 1],
            [20, 't_120', 2],
            [30, 'pcanywhere', 3],
            [40, 'cvs', 4]
        ]
        self.reboot_required = True

    def test_ShaperTrafficOneFourFlowsPassthroughUnshapedInBridgeMode(self):
        self.systemVxoaShaperTrafficOne()