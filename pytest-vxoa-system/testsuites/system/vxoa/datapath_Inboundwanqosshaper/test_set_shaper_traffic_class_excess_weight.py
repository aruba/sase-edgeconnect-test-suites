import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperTrafficClassExcessWeight
]
class TestSetShaperTrafficClassExcessWeight(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3315:CLI - Set shaper inbound wan accuracy
    Set shaper inbound wan accuracy and verify
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'excess-weight'
        self.sub_key = 'excess'
        self.sub_value = random.randint(1, 10000)

    def test_SetShaperTrafficClassExcessWeight(self):
        self.systemVxoaShaperInboundTemp()