import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneEightFlowsMaxBandwidthInBridgeMode
]
class TestShaperTrafficOneEightFlowsMaxBandwidthInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3366:Shapper Traffic 1 interfaces - 8 flows to test Max Bandwidth,in bridge mode.
    8 flows 1 interface to test Max Bandwidth,in bridge mode.
    author: jhuang
    """

    def init(self):
        self.apps = ['default','real-time','interactive','best-effort']
        self.uda = [['aol','3par'],['t_120','yahoo_im'],['pcanywhere','pptp'],['cvs','citrix-ima']]
        self.ports = [5191,5781,1503,5001,5631,1723,2401,2513]
        self.tc = [1,2,3,4]
        self.tcBw = [30,30,20,20]
        self.expBw = [30,30,30,30,20,20,20,20]
        self.routeMap = [
            [10, 'default', 'tunnel tunnel_1', 'pass-through'],
            [20, 'real-time', 'tunnel tunnel_1', 'pass-through'],
            [30, 'interactive', 'tunnel tunnel_1', 'pass-through'],
            [40, 'best-effort', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'default', 1],
            [20, 'real-time', 2],
            [30, 'interactive', 3],
            [40, 'best-effort', 4]
        ]
        self.reboot_required = True

    def test_ShaperTrafficOneEightFlowsMaxBandwidthInBridgeMode(self):
        self.systemVxoaShaperTrafficOne()