import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetInvalidShaperTrafficClassMaxWaitTime
]
class TestSetInvalidShaperTrafficClassMaxWaitTime(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3325:CLI - Set invalid shaper inbound max wait time
    Set invalid shaper inbound max wait time, verify error message.
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'max-wait'
        self.sub_key = 'max_wait'
        self.sub_value = random.randint(1000001, 2000000)
        self.config_error = self.drive_data['error_max_wait'][0] % self.sub_value

    def test_SetInvalidShaperTrafficClassMaxWaitTime(self):
        self.systemVxoaShaperInboundTemp()