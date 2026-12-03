import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperPriorityForInvalidTrafficClass
]
class TestSetShaperPriorityForInvalidTrafficClass(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3332:CLI - Set shaper inbound traffic class priority for invalid traffic class
    Set shaper inbound traffic class priority for invalid traffic class, verify error message
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(11,20)
        self.sub_item = 'priority'
        self.sub_key = 'priority'
        self.sub_value = random.randint(1, 10)
        self.config_error = self.drive_data['error_traffic_class'][0] % self.config_value

    def test_SetShaperPriorityForInvalidTrafficClass(self):
        self.systemVxoaShaperInboundTemp()