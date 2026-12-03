import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc01_verify_passthrough_tunnnel_wan_int
]
class TestVerifyPassthroughTunnnelWanInt(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52166: Verify that pass-through tunnels are created for all WAN interfaces.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc01_verify_passthrough_tunnnel_wan_int(self):
        self.systemVxoaIntPassShape(overlay="mplsfb", check_wan_pass_tunnel=True, verify_qos_shaping=False, stoptraffic=False)
