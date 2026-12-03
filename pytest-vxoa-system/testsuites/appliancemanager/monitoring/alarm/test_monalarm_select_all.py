import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monalarm,
    pytest.mark.test_monalarm_select_all
]
class TestMonAlarmSelectAll(unittest.TestCase):
    """
    sel-654: Verify the Select All/Deselect All button in Alarm page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_MonAlarmSelectAll(self):
        self.page = MonAlarm()
        self.step.genStep("Generate 2 alarms")
        restRaiseAppAlarm()
        restRaiseAppAlarm(alarm='262158')
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        orig_table = self.page.tb.data()
        select_all = self.page.be.button(ui_name=self.page.el['button def_select_all'])
        self.step.genStep("Click 'Select All' button and verify")
        select_all.click(1)
        deselect_all = self.page.be.button(ui_name=self.page.el['button deselect_all'])
        assert_true(deselect_all.is_displayed())
        assert_false(select_all.is_existed())
        for i in range(len(orig_table)):
            cell = self.page.tb.select(row=i+1, column=self.page.el['table time'], click=None)
            assert_true(cell['selected'])
        self.step.genStep("Click 'Deselect All' button and verify")
        deselect_all.click(1)
        assert_true(select_all.is_displayed())
        assert_false(deselect_all.is_existed())
        for i in range(len(orig_table)):
            cell = self.page.tb.select(row=i+1, column=self.page.el['table time'], click=None)
            assert_false(cell['selected'])
        self.step.genStep("Select All alarms one by one and verify")
        self.page.tb.select(row=list(range(1, len(orig_table)+1)),column=self.page.el['table time'])
        assert_true(deselect_all.is_displayed())
        assert_false(select_all.is_existed())
        for i in range(len(orig_table)):
            cell = self.page.tb.select(row=i+1, column=self.page.el['table time'], click=None)
            assert_true(cell['selected'])
        self.step.genStep("Select only one alarm and verify")
        self.page.tb.select(row=1, column=self.page.el['table time'])
        assert_true(select_all.is_displayed())
        assert_false(deselect_all.is_existed())
        cell = self.page.tb.select(row=1, column=self.page.el['table time'], click=None)
        assert_true(cell['selected'])
        
    def tearDown(self):
        try:
            restClearAppAlarm()
            restClearAppAlarm(alarm='262158')
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
