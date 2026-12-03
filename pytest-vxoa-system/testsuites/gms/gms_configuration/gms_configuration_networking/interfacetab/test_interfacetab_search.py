import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_search
]
class TestInterfaceTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: rwei
    """
    def init(self):
        self.report = InterfaceTab()
        
    def test_InterfaceTabSearch(self):
        self.reportSearchTemp()
