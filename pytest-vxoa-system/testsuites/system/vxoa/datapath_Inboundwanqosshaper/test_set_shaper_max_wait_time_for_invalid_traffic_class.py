import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperMaxWaitTimeForInvalidTrafficClass
]
class TestSetShaperMaxWaitTimeForInvalidTrafficClass(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3326:CLI - Set shaper inbound max wait time for invalid traffic class
    Set shaper inbound max wait time for invalid traffic class, verify error message.
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(11,20)
        self.sub_item = 'max-wait'
        self.sub_key = 'max_wait'
        self.sub_value = random.randint(1, 1000000)
        self.config_error = self.drive_data['error_traffic_class'][0] % self.config_value

    def test_SetShaperMaxWaitTimeForInvalidTrafficClass(self):
        self.systemVxoaShaperInboundTemp()
