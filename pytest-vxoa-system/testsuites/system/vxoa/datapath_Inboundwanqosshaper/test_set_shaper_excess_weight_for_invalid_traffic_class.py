import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperExcessWeightForInvalidTrafficClass
]
class TestSetShaperExcessWeightForInvalidTrafficClass(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3320:CLI - Set shaper excess weight for invalid traffic class
    Set shaper excess weight for invalid traffic class, verify error message.
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(11,20)
        self.sub_item = 'excess-weight'
        self.sub_key = 'excess'
        self.sub_value = random.randint(1, 10000)
        self.config_error = self.drive_data['error_traffic_class'][0] % self.config_value

    def test_SetShaperExcessWeightForInvalidTrafficClass(self):
        self.systemVxoaShaperInboundTemp()