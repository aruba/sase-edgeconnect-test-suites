import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.realtimechartstab,
    pytest.mark.test_realtimechartstab_default_view,
    pytest.mark.sanity_test
]
class TestRealtimechartstabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify realtime charts tab default view
    author: zzhou
    """
    def init(self):  
        self.report = RealtimechartsTab()
        self.exp_btn_status = {}

    def before(self):
        self.help_link =True
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
    
    def test_RealtimechartstabDefaultView(self):
        self.reportDefaultViewTemp()
