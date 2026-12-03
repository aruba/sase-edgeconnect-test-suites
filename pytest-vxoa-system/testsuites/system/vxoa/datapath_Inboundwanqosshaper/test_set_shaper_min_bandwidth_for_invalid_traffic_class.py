import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperMinBandwidthForInvalidTrafficClass
]
class TestSetShaperMinBandwidthForInvalidTrafficClass(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3329:CLI - Set shaper inbound min-bandwidth for invalid traffic class
    Set shaper inbound min-bandwidth for invalid traffic class, verify error message.
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(11,20)
        self.sub_item = 'min-bandwidth'
        self.sub_key = 'min_bw'
        self.sub_value = random.randint(0, 100)
        self.config_error = self.drive_data['error_traffic_class'][0] % self.config_value

    def test_SetShaperMinBandwidthForInvalidTrafficClass(self):
        self.systemVxoaShaperInboundTemp()