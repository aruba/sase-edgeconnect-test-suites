import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc13_Passthrough_shaping_reboot
]
class TestPassthroughShapingReboot(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52305: Validate passthrough traffic shaping over Overlay passthrough tunnels with Reboot.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc13_Passthrough_shaping_reboot(self):
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_wan_shaper=True, disable_int_shaper=True,
                                    send_passthrough_traffic=True, rebootapp=True)
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_wan_shaper=True, disable_int_shaper=True, send_passthrough_traffic=True)
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_int_shaper=True, send_passthrough_traffic=True)

