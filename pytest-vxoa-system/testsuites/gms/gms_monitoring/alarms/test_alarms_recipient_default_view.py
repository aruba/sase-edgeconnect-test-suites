import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_recipient_default_view
]
class TestAlarmsRecipientDefaultView(unittest.TestCase):
    """
    sel-1120:Verify default view of alarm recipients
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = AlarmTab()
        self.menu = Menu()
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        time.sleep(3)

    def test_alarmsRecipientDefaultView(self):
        self.step.genStep("Go to the dailog page of alarms recipient.")
        self.page.be.button(ui_name=self.page.el['button def_alarm_recipient']).click(3)
        dlg_section = self.page.be.icon(attr=self.page.el['section alarm_recipients']).xpath
        
        self.step.genStep("Verify buttons are displayed.")
        assert_true(self.page.be.text(ui_name=self.page.el['text alarm_recipients'], ignore_hidden=True, section=self.page.el['text alarm_recipients']).is_displayed())
        assert_true(self.page.be.text(ui_name=self.page.el['text alarm_recipients'], ignore_hidden=True, section=self.page.el['text alarm_recipients']).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button add_recipient'], section=dlg_section).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button save'], section=self.page.el['text alarm_recipients']).is_displayed())
        assert_false(self.page.be.button(ui_name=self.page.el['button save'], section=self.page.el['text alarm_recipients']).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button reload'], section=self.page.el['text alarm_recipients']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text alarm_recipients']).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button reload'], section=self.page.el['text alarm_recipients']).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text alarm_recipients']).is_displayed())
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox search'], section=dlg_section).is_displayed())
        
        self.table = self.page.tb(index=self.page.el['table rec_conf_name'],
                                table=self.page.be.icon(attr=self.page.el['section alarm_recipients']).xpath)
        self.step.genStep("Verify the Alarm Recipients table header is correct.")
        exp_hdr = list(self.page.be.dict_filter(self.page.el, ['table rec_']).values())
        act_hdr = [x for x in self.table.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
