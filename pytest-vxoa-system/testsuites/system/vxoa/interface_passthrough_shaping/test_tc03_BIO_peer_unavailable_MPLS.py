import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_tc03_BIO_peer_unavailable_MPLS
]
class TestBIOpeerunavailableMPLS(SystemVxoaIntPassthroughShapeTemp, TestCase):
    """
    VXOA-52168: BIO Peer Unavailable-MPLS1 :Validate passthrough traffic shaping over Overlay passthrough tunnels.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga']
        self.flow_count = 1
        self.sp = self.sps[2]


    def test_tc03_BIO_peer_unavailable_MPLS(self):
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_wan_shaper=True, disable_int_shaper=True, send_passthrough_traffic=True)
        self.systemVxoaIntPassShape(overlay='mplsfb', enable_int_shaper=True, send_passthrough_traffic=True)

