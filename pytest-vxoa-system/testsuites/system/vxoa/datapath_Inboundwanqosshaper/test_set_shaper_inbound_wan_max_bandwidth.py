import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetShaperInboundWanMaxBandwidth
]
class TestSetShaperInboundWanMaxBandwidth(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3302:CLI - Set shaper inbound wan max bandwidth
    Set shaper inbound wan max bandwidth, verify in the webUI
    author: jhuang
    """

    def init(self):
        self.config_item = 'max-bandwidth'
        self.rest_key = 'max_bw'
        self.config_value = random.randint(0,100000000)
        sp_version = getApplianceVersion(self.spsession, 'first_3d_int')
        self.vxoa_beyond819 = compareApplianceVersion(self.spsession, (lab_credentials.get('ip_0355')))
        if self.vxoa_beyond819:
            self.config_value = random.randint(1,4000)

    def test_SetShaperInboundWanMaxBandwidth(self):
        self.systemVxoaShaperInboundTemp()