import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetInvalidShaperTrafficClassPriority
]
class TestSetInvalidShaperTrafficClassPriority(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3331:CLI - Set invalid shaper inbound traffic class priority
    Set invalid shaper inbound traffic class priority, verify error message.
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'priority'
        self.sub_key = 'priority'
        self.sub_value = random.randint(11, 20)
        self.config_error = self.drive_data['error_priority'][0] % self.sub_value

    def test_SetInvalidShaperTrafficClassPriority(self):
        self.systemVxoaShaperInboundTemp()