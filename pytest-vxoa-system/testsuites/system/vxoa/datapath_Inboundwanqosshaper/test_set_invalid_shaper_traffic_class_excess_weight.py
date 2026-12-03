import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetInvalidShaperTrafficClassExcessWeight
]
class TestSetInvalidShaperTrafficClassExcessWeight(SystemVxoaShaperInboundTemp, TestCase):
    """
     vxoa-3319:CLI - Set invalid shaper excess weight
    Set invalid shaper excess weight, verify error message reported.
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'excess-weight'
        self.sub_key = 'excess'
        self.sub_value = random.randint(10001, 20000)
        self.config_error = self.drive_data['error_excess_weight'][0] % self.sub_value

    def test_SetInvalidShaperTrafficClassExcessWeight(self):
        self.systemVxoaShaperInboundTemp()