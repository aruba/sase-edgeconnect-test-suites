import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.applyoverlays,
    pytest.mark.test_applyoverlays_search
]
class TestApplyOverlaysSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify Apply overlays page search function
    author: zzhou
    """
    def init(self): 
        self.report = ApplyOverlays()
        self.search_column = self.report.el['table app_host']
        
    def test_Applyoverlays_Search(self):
        self.reportSearchTemp(config_req=False)


        


