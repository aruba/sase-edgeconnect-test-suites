import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monalarm,
    pytest.mark.test_monalarm_default_view
]
class TestMonAlarmDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-652: Verify the default view of Monitoring - Alarms page
    author: rwei
    """
    def init(self):
        self.page = MonAlarm()
        self.exp_btn_status = {self.page.el['button def_refresh']:True,
                               self.page.el['button def_ack']:False,
                               self.page.el['button def_unack']:False,
                               self.page.el['button def_clear']:False}
        self.help_section = self.title_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        
    def after(self):
        if self.page.tb.data():
            self.step.genStep("Verify '%s' button is enabled" % self.page.el['button def_select_all'])
            assert_true(self.page.be.button(ui_name=self.page.el['button def_select_all']).is_enabled())
        else:
            self.step.genStep("Verify '%s' button is disabled" % self.page.el['button def_select_all'])
            assert_false(self.page.be.button(ui_name=self.page.el['button def_select_all']).is_enabled())
        
    def test_MonAlarmDefaultView(self):
        self.vxoaDefaultViewTemp()
