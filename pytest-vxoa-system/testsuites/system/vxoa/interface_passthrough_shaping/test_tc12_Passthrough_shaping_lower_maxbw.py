import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc12_Passthrough_shaping_lower_maxbw
]
class TestPassthroughShapingLowerMaxbw(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52177: Validate passthrough traffic shaping with interface shaper bandwidth greater than global shaper bandwidth.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]
        self.wanshaper_maxbw = 3000
        self.intshaper_maxbw = 4000
        self.wanshaper_expected_maxbw_mb = 3.0
        self.intshaper_expected_maxbw_mb = 3.0


    def test_tc12_Passthrough_shaping_lower_maxbw(self):
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_wan_shaper=True, disable_int_shaper=True, send_passthrough_traffic=True, verify_qos_shaping=False, verify_interface_stat=True)
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_int_shaper=True, send_passthrough_traffic=True, verify_qos_shaping=False, verify_interface_stat=True)
        self.wanshaper_maxbw = 4000
        self.intshaper_maxbw = 3000
        self.wanshaper_expected_maxbw_mb = 2.0
        self.intshaper_expected_maxbw_mb = 2.0

