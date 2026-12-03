import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.licensetab,
    pytest.mark.test_licensestab_search
]
class TestLicensestabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify License tab page search function
    author: zzhou
    """
    def init(self): 
        self.report = Licensestab()
        self.search_column = self.report.el['table hostname']
        
    def test_Licensestab_Search(self):
        self.reportSearchTemp(config_req=False)
