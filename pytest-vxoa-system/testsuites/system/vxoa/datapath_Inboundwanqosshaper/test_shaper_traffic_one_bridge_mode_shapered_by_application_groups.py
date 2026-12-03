import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneShapedApplicationGroupInBridgeMode
]
class TestShaperTrafficOneShapedApplicationGroupInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3369:Shapper Traffic 1 interfaces - Create groups with multiple apps each,in bridge mode.
    Create groups with multiple apps each, reference them in the shapers traffic class and QOS policy,
    send applications traffic and verify it is shaped.accordingly,in bridge mode.
    author: jhuang
    """

    def init(self):
        self.apps = ['real-time','interactive']
        self.uda = [['8x8','Mgcp'],['Airs','Ammyy','Aol_im']]
        self.ports = [5197,2727,1481,5931,531]
        self.tc = [1,2,3,4]
        self.tcBw = [0,40,20,0]
        self.expBw = [40,40,20,20,20]
        self.routeMap = [
            [10, 'real-time', 'tunnel tunnel_1', 'pass-through'],
            [20, 'interactive', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'real-time', 2],
            [20, 'interactive', 3]
        ]
        self.reboot_required = True

    def test_ShaperTrafficOneShapedApplicationGroupInBridgeMode(self):
        self.systemVxoaShaperTrafficOne()
