import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetInvalidShaperInboundWanAccuracy
]
class TestSetInvalidShaperInboundWanAccuracy(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3317:CLI - Set invalid shaper inbound wan accuracy
    Set invalid shaper inbound wan accuracy, verify error message reported.
    author: jhuang
    """

    def init(self):
        self.config_item = 'accuracy'
        self.rest_key = 'accuracy'
        self.config_value = random.randint(1000001, 2000000)
        self.config_error = self.drive_data['error_accuracy'][0] % self.config_value

    def test_SetInvalidShaperInboundWanAccuracy(self):
        self.systemVxoaShaperInboundTemp()






