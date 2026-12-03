import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_options_save_cancel
]
class TestReportOptionsSaveCancel(unittest.TestCase):
    """
    Verify the options under sections "Application Charts", "Tunnel Charts", "Appliance Charts"can be saved and canceled
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.rct = ReportConfTab()
        self.tabnav = TabNav()
        menu = Menu()
        menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        self.newreport = genRandomChar('alphabet', 8)
        self.savemsg = self.rct.el['text save_msg'] % self.newreport
        self.rct.createReport(self.newreport)
    
    def __setOptions(self):
        for val in list(self.rct.be.dict_filter(self.rct.el, ['def_atc', 'def_tc', 'def_acc']).values()):
            opt = self.rct.be.checkbox(ui_name=val, section=self.rct.be.icon(attr=self.rct.el['icon el_section']).xpath)
            opt.set(not opt.value)
        selector = self.rct.be.select(ui_name=self.rct.el['select top'])
        selector.set(random.choice(selector.options))
        selector = self.rct.be.select(ui_name=self.rct.el['select traffic_type'], num=2)
        selector.set(random.choice(selector.options))
    
    def __getCurrentValue(self):
        current_value = {}
        for val in list(self.rct.be.dict_filter(self.rct.el, ['def_atc', 'def_tc', 'def_acc']).values()):
            opt = self.rct.be.checkbox(ui_name=val, section=self.rct.be.icon(attr=self.rct.el['icon el_section']).xpath)
            current_value[val] = opt.value
        current_value['select1'] = self.rct.be.select(ui_name=self.rct.el['select top']).value
        current_value['select2'] = self.rct.be.select(ui_name=self.rct.el['select traffic_type'], num=2).value
        return current_value
    
    def test_reportOptionsSaveCancel(self):
        self.step.genStep("Change the status of the options and save them")
        self.__setOptions()
        changed_value = self.__getCurrentValue()
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
        self.step.genStep("Click 'Save' button and refresh the page")
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click()#Save
        #assert_true(self.rct.elementSavedMsg(self.savemsg))
        Sel().refresh()
        self.tabnav.switch(self.rct.menu_nav[1])
        self.rct.currentReport(self.newreport)
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
        self.step.genStep("Verify the changes are saved")
        current_value = self.__getCurrentValue()
        self.step.genInfo("Current value: %s, Expected value: %s" % (changed_value, current_value))
        assert_equal(changed_value, current_value)
        
        self.step.genStep("Restore the changes and save them")
        self.__setOptions()
        changed_value = self.__getCurrentValue()
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
        self.step.genStep("Click 'Save' button and refresh the page")
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click()#Save
        #assert_true(self.rct.elementSavedMsg(self.savemsg))
        Sel().refresh()
        self.tabnav.switch(self.rct.menu_nav[1])
        self.rct.currentReport(self.newreport)
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
        self.step.genStep("Verify the changes are saved")
        current_value = self.__getCurrentValue()
        self.step.genInfo("Current value: %s, Expected value: %s" % (changed_value, current_value))
        assert_equal(changed_value, current_value)
        
        self.step.genStep("Change the status of the options and cancel them")
        expect_value = self.__getCurrentValue()
        self.__setOptions()
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
        self.step.genStep("Click 'Cancel' button to restore the value")
        self.rct.be.button(ui_name=self.rct.el['button def_cancel']).click()
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())#Save
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())#Cancel
        current_value = self.__getCurrentValue()
        self.step.genInfo("Current value: %s, Expected value: %s" % (current_value, expect_value))
        assert_equal(current_value, expect_value)
        
    def tearDown(self):
        try:
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
