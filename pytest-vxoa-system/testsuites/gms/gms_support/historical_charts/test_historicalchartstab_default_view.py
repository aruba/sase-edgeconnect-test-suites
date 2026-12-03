import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.historicalchartstab,
    pytest.mark.test_historicalchartstab_default_view,
    pytest.mark.sanity_test
]
class TestHistoricalchartsTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify Historical charts tab default view
    author: zzhou
    """
    def init(self):  
        self.report = HistoricalchartsTab()
        self.exp_btn_status = {}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
    
    def test_HistoricalchartsTabDefaultView(self):
        self.reportDefaultViewTemp()
