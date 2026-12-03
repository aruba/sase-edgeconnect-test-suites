import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestSetInvalidShaperInboundWanMaxBandwidth
]
class TestSetInvalidShaperInboundWanMaxBandwidth(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3308:CLI - Set invalid shaper inbound wan max bandwidth
    Set invalid shaper inbound wan max bandwidth, verify error message reported
    author: jhuang
    """
    def init(self):
        self.config_item = 'max-bandwidth'
        self.rest_key = 'max_bw'
        self.config_value = random.randint(100000001, 200000000)
        sp_version=getApplianceVersion(self.spsession,'first_3d_int')
        self.vxoa_beyond819 = compareApplianceVersion(self.spsession, (lab_credentials.get('ip_0355')))
        if self.vxoa_beyond819:
            self.config_value = random.randint(1000000000, 1000000010)
            self.config_error = self.drive_data['error_accuracy'][2]
        else:
            self.config_error = self.drive_data['error_max_bandwidth'][0] % self.config_value

    def test_SetInvalidShaperInboundWanMaxBandwidth(self):
        self.systemVxoaShaperInboundTemp()