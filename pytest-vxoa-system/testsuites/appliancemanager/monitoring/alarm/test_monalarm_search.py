import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monalarm,
    pytest.mark.test_monalarm_search
]
class TestMonAlarmSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    sel-659: Verify Search can filter correctly -- Monitoring Alarms page
    author: rwei
    """
    def init(self):
        self.page = MonAlarm()
        self.search_columns = [self.page.el['table severity']]
        
    def before(self):
        self.step.genStep("Generate 2 alarms")
        restRaiseAppAlarm()
        restRaiseAppAlarm(alarm='262158')
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        
    def restore(self):
        self.step.genStep("Clear the 2 alarms")
        restClearAppAlarm()
        restClearAppAlarm(alarm='262158')
        
    def test_MonAlarmSearch(self):
        self.vxoaTableSearchTemp()
