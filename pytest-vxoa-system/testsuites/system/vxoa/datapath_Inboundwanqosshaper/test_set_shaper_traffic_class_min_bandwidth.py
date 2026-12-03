import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperTrafficClassMinBandwidth
]
class TestSetShaperTrafficClassMinBandwidth(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3327:CLI - Set shaper inbound min-bandwidth
    Set shaper traffic class max-bandwidth, verify in the webUI
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'min-bandwidth'
        self.sub_key = 'min_bw'
        self.sub_value = random.randint(0, 100)

    def test_SetShaperTrafficClassMinBandwidth(self):
        self.systemVxoaShaperInboundTemp()