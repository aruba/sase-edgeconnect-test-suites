import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_active_search
]
class TestAlarmsActiveSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: llei
    """
    def init(self):
        self.report = AlarmTab()
        self.search_column = self.report.el['table act_host_name']
        restRaiseAppAlarm()
    
    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_active']).click(2)
    
    def after(self):
        restClearAppAlarm()
        
    def test_AlarmsActiveSearch(self):
        self.reportSearchTemp()
