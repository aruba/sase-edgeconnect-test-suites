import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc04_BIO_peer_unavailable_Best_route
]
class TestBIOpeerunavailableBestRroute(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52169: BIO Peer Unavailable-Best route :Validate passthrough traffic shaping over Interface passthrough tunnels.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]
        self.tunnelUpCount = 7


    def test_tc04_BIO_peer_unavailable_Best_route(self):
        self.systemVxoaIntPassShape(overlay='bestroutefb', enable_wan_shaper=True, disable_int_shaper=True, send_passthrough_traffic=True)
        self.systemVxoaIntPassShape(overlay='bestroutefb', enable_int_shaper=True, send_passthrough_traffic=True)
        self.tunnelUpCount = 8
