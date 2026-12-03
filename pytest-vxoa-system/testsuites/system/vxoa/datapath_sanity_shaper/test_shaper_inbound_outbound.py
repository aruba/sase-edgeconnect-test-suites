import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.datapath_sanity_shaper_ec,
    pytest.mark.TestShaperInboundOutbound
]
class TestShaperInboundOutbound(SystemVxoaShaperSanityTemp, TestCase):
    """
    vxoa-3539:Shaper - Inbound/Outbound
    author: jhuang
    """
    def test_ShaperInboundOutbound(self):
        self.systemVxoaShaperSanityTemp()