import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestShaperTrafficOneSwitchTCRatesInBridgeMode
]
class TestShaperTrafficOneSwitchTCRatesInBridgeMode(SystemVxoaShaperTrafficOne, TestCase):
    """
    vxoa-3383:Shapper Traffic 1 interfaces - Switch traffic class rates, after a ,in bridge mode.
    Switch traffic class rates, verify the traffic rates are changed,in bridge mode.
    author: jhuang
    """

    def init(self):
        self.ports = [3225,2481]
        self.tc = [2,3]
        self.tcBw = [80,20]
        self.expBw = [80,20]
        self.modBw = [20,80]
        self.expModBw = [20,80]
        self.routeMap = [
            [10, 'fcip', 'tunnel tunnel_1', 'pass-through'],
            [20, 'oracle', 'tunnel tunnel_1', 'pass-through']
        ]
        self.qosMap = [
            [10, 'fcip', 2],
            [20, 'oracle', 3]
        ]
        self.reboot_required = True
        self.fTime = 300
        self.tTime = 120
        self.lan_rx_bytes_before = []
        self.lan_rx_bytes_after = []

    def test_ShaperTrafficOneSwitchTCRatesInBridgeMode(self):
        self.systemVxoaShaperTrafficOne()

        self.tcBw = [20,80]
        self.expBw = [20,80]

        self.systemVxoaShaperTrafficOne()
