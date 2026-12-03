import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.vrrptab,
    pytest.mark.test_vrrptab_select_appliances
]
class TestVRRPTabSelectAppliances(ReportSelAppliancesTemp, unittest.TestCase):
    """
    Verify VRRP report is correct when we select different appliances.
    author: rwei
    """
    def init(self):
        self.report = VRRPTab()

    def test_VRRPTabSelectAppliances(self):
        self.reportSelAppliancesTemp()
