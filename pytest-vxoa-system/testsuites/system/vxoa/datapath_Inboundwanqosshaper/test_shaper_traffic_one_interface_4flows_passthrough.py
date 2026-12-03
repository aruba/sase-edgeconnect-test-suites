import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneFourFlowsPassthrough
]
class TestShaperTrafficOneFourFlowsPassthrough(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3379:Shaper Traffic 1 interface - 4 flows 1 interface passthrough, Inline Route Mode
    4 flows 1 interface passthrough, verify the 4 traffic classes data rate reflect the max BW allocation accordingly.
    author: jhuang
    """

    def init(self):
        self.apps = ['aol', 't_120', 'pcanywhere', 'cvs']
        self.ports = [5191, 1503, 5631, 2401]
        self.tc = [1, 2, 3, 4]
        self.tcBw = [30, 30, 20, 20]
        self.expBw = [30, 30, 20, 20]
        self.routeMap = [
            [10, 'aol', 'pass-through shaped', ''],
            [20, 't_120', 'pass-through shaped', ''],
            [30, 'pcanywhere', 'pass-through shaped', ''],
            [40, 'cvs', 'pass-through shaped', '']
        ]
        self.qosMap = [
            [10, 'aol', 1],
            [20, 't_120', 2],
            [30, 'pcanywhere', 3],
            [40, 'cvs', 4]
        ]
        self.reboot_required = True
        self.skip_errors = True

    def test_ShaperTrafficOneFourFlowsPassthrough(self):
        self.systemVxoaShaperTrafficOne()