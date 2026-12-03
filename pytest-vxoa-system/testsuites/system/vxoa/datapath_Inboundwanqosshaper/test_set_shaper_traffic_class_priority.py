import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperTrafficClassPriority
]
class TestSetShaperTrafficClassPriority(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3330:CLI - Set shaper inbound traffic class priority
    Set shaper inbound traffic class priority, verify in the webUI
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'priority'
        self.sub_key = 'priority'
        self.sub_value = random.randint(1, 10)

    def test_SetShaperTrafficClassPriority(self):
        self.systemVxoaShaperInboundTemp()