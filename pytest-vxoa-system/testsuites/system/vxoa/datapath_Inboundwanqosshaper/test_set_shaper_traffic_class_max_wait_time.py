import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperTrafficClassMaxWaitTime
]
class TestSetShaperTrafficClassMaxWaitTime(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3324:CLI - Set shaper inbound max wait time
    Set shaper inbound max wait time, verify in the webUI
    author: jhuang
    """

    def init(self):
        self.config_item = 'traffic-class'
        self.rest_key = 'traffic-class'
        self.config_value = random.randint(1,10)
        self.sub_item = 'max-wait'
        self.sub_key = 'max_wait'
        self.sub_value = random.randint(1, 1000000)

    def test_SetShaperTrafficClassMaxWaitTime(self):
        self.systemVxoaShaperInboundTemp()