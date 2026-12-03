import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.softwareversiontab,
    pytest.mark.softwareversionTC_03
]
class TestSoftwareVersionSelect(ReportSelAppliancesTemp, unittest.TestCase):
    """
    Verify the details displayed in Software Version tab when we select different Appliances
    author: yizhang
    """
    def init(self):
        self.report = SoftwareVersionTab()
        
    def test_SoftwareVersionSelect(self):
        self.reportSelAppliancesTemp()
