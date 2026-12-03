import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneFourFlowsMaxBandwidth
]
class TestShaperTrafficOneFourFlowsMaxBandwidth(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3373:Shaper Traffic 1 interface - 4 flows 1 interface to test Max Bandwidth, Inline Route Mode
    4 flows 1 interface to test Max Bandwidth accord with the max BW percent allocation for traffics.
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
        self.reboot_required = True
        self.skip_errors = True

    def test_ShaperTrafficOneFourFlowsMaxBandwidth(self):
        self.systemVxoaShaperTrafficOne()