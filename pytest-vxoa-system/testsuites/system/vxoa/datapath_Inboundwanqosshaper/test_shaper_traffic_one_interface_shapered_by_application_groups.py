import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneShapedApplicationGroup
]
class TestShaperTrafficOneShapedApplicationGroup(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3377:Shaper Traffic 1 interface - shaped by application group, Inline Route Mode
    Create groups with multiple apps each, reference them in the shapers traffic class and QOS policy,
    send applications traffic and verify it is shaped accordingly.
    author: jhuang
    """

    def init(self):
        self.apps = ['real-time','interactive']
        self.uda = [['imap','imap4s'],['nntp','nntps','edonkey']]
        self.ports = [143,585,119,563,4661]
        self.tc = [1,2,3,4]
        self.tcBw = [0,70,30,0]
        self.expBw = [70,70,30,30,30]
        self.routeMap = [
            [10, 'real-time', 'tunnel tunnel_1', 'pass-through'],
            [20, 'interactive', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'real-time', 2],
            [20, 'interactive', 3]
        ]
        self.reboot_required = True
        self.skip_errors = True

    def test_ShaperTrafficOneShapedApplicationGroup(self):
        self.systemVxoaShaperTrafficOne()