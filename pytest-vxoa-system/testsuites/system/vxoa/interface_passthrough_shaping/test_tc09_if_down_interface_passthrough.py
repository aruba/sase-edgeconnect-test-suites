import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc09_if_down_interface_passthrough
]
class TestIfDownInterfacePassthrough(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52174: Validate passthrough traffic shaping over interface passthrough tunnels by interface down.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]
        self.tunnelUpCount = 7


    def test_tc09_if_down_interface_passthrough(self):
        self.applyOverlays(overlay="bestroutefb")
        self.changeinterfacestate(int="wan0", state="down")
        self.tunnelUpCount = 3
        self.systemVxoaIntPassShape(overlay='bestroutefb', enable_wan_shaper=True, disable_int_shaper=True, verify_qos_shaping=True, send_tunnel_traffic=True)
        time.sleep(120) # waiting for previous flows to be cleared
        self.systemVxoaIntPassShape(overlay='bestroutefb', enable_int_shaper=True, verify_qos_shaping=False, send_tunnel_traffic=True, stoptraffic=False)
        self.verifyqosstat(shaper_type="wan_shaper")
        self.verifyintstat(int="wan1", expected_tx_mb=4.0)
        self.changeinterfacestate(int="wan0", state="up")
        self.tunnelUpCount = 8
