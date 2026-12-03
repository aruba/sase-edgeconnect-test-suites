import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_select
]
class TestInterfaceTabSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify interfaces report is displayed correctly when selecting different appliances.
    author: rwei
    """
    def init(self):
        self.report = InterfaceTab()
    
    def test_interfaceTabSelect(self):
        self.reportSelAppliancesTemp()
