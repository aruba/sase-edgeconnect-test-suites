import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarm_default_view,
    pytest.mark.sanity_test,
    pytest.mark.skip()
]
class TestAlarmDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of the Alarm tab.
    author: llei
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.menu = Menu()
        self.report = AlarmTab()  
        self.exp_btn_status = {self.report.el['button def_refresh']:True,self.report.el['button def_alarm_recipient']:True,self.report.el['button def_select_all']:True,self.report.el['button def_ack']:False,self.report.el['button def_unack']:False,self.report.el['button def_clear']:False}
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_alarmDefaultView(self):
        self.reportDefaultViewTemp()
    
    def verifyTable(self):
        self.step.genStep("Verify the active table header is correct.")
        self.report.be.button(ui_name=self.report.el['button def_active']).click(2)
        exp_hdr = list(self.report.be.dict_filter(self.report.el, ['table act_']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
        self.step.genStep("Verify the history table header is correct.")
        self.report.be.button(ui_name=self.report.el['button def_history'],).click(2)
        exp_hdr = list(self.report.be.dict_filter(self.report.el, ['table his_']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
        self.step.genStep("Verify the all table header is correct.")
        self.report.be.button(ui_name=self.report.el['button def_all']).click(2)
        exp_hdr = list(self.report.be.dict_filter(self.report.el, ['table all_']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
