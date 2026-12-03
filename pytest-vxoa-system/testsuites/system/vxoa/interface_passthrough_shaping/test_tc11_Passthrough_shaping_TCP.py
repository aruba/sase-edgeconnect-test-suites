import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc11_Passthrough_shaping_TCP
]
class TestPassthroughShapingTCP(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52176: Validate passthrough traffic shaping over Overlay passthrough tunnels for TCP traffic.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]
        self.tcp_ports = ['5781', '1503', '5631', '2401']
        self.udp_ports = []
        self.traffic_protocol = "tcp"



    def test_tc11_Passthrough_shaping_TCP(self):
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_wan_shaper=True, disable_int_shaper=True, send_passthrough_traffic=True)
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_int_shaper=True, send_passthrough_traffic=True)
        self.udp_ports = ['5781', '1503', '5631', '2401']
        self.tcp_ports = []
        self.traffic_protocol = "udp"

