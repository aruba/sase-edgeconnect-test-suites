import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperTrafficClassMaxBandwidth
]
class TestSetShaperTrafficClassMaxBandwidth(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3321:CLI - Set shaper traffic class max-bandwidth
    Set shaper traffic class max-bandwidth, verify in the webUI
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'max-bandwidth'
        self.sub_key = 'max_bw'
        self.sub_value = random.randint(0, 100)

    def test_SetShaperTrafficClassMaxBandwidth(self):
        self.systemVxoaShaperInboundTemp()