import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperInboundWanAccuracy
]
class TestSetShaperInboundWanAccuracy(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3315:CLI - Set shaper inbound wan accuracy
    Set shaper inbound wan accuracy and verify
    author: jhuang
    """

    def init(self):
        self.config_item = 'accuracy'
        self.rest_key = 'accuracy'
        sp_version = getApplianceVersion(self.spsession, 'first_3d_int')
        if sp_version >= 819:
            self.config_value = random.randint(0,4000)
        else:
            self.config_value = random.randint(0,1000000)

    def test_SetShaperInboundWanAccuracy(self):
        self.systemVxoaShaperInboundTemp()