import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetInvalidShaperTrafficClassMaxBandwidth
]
class TestSetInvalidShaperTrafficClassMaxBandwidth(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3322:CLI - Set invalid shaper traffic class max-bandwidth
    Set invalid shaper traffic class max-bandwidth, verify error message.
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'max-bandwidth'
        self.sub_key = 'max_bw'
        self.sub_value = random.randint(101, 200)
        self.config_error = self.drive_data['error_max_bw'][0] % self.sub_value

    def test_SetInvalidShaperTrafficClassMaxBandwidth(self):
        self.systemVxoaShaperInboundTemp()