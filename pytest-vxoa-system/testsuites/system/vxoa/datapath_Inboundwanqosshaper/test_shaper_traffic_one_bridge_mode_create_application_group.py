import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneCreateApplicationGroupInBridgeMode
]
class TestShaperTrafficOneCreateApplicationGroupInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3368:Shapper Traffic 1 interfaces - Create an application group, in bridge mode
    Create an application group and add a QOS rule to use the group use the QOS policy in a shaper TC,
    verify the shaper can shape the group TC
    author: jhuang
    """

    def init(self):
        self.apps = ['real-time']
        #self.uda = [['t_120','oracle']]
        #self.ports = [1521,1503]
        self.uda = [['H_323', 'Mgcp']]
        self.ports = [1720,2427]
        self.tc = [2]
        self.tcBw = [30]
        self.expBw = [30,30]
        self.routeMap = [
            [10, 'real-time', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'real-time', 2]
        ]
        self.reboot_required = True

    def test_ShaperTrafficOneCreateApplicationGroupInBridgeMode(self):
        self.systemVxoaShaperTrafficOne()