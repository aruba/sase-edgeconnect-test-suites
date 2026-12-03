import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc02_verify_passthrough_tunnnel_lan_int
]
class TestVerifyPassthroughTunnnelLanInt(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52167: Verify that pass-through tunnels are created for all LAN interfaces.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc02_verify_passthrough_tunnnel_lan_int(self):
        self.systemVxoaIntPassShape(overlay="mplsfb", check_lan_pass_tunnel=True, verify_qos_shaping=False, stoptraffic=False)
