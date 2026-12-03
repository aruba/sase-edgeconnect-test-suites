import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarm_recipient_search
]
class TestAlarmRecipientSearch(unittest.TestCase):
    """
    sel-1122:Verify 'Search' work well on the dialog of alarm recipients
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = AlarmTab()
        self.menu = Menu()
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])

    def test_alarmRecipientSearch(self):
        self.step.genStep("Add a new entry.")
        self.page.be.button(ui_name=self.page.el['button def_alarm_recipient']).click(3)
        
        self.table = self.page.tb(index=self.page.el['table rec_conf_name'],
                                table=self.page.be.icon(attr=self.page.el['section alarm_recipients']).xpath)
        self.table.delete()
        test_data = [{self.page.el['table rec_conf_name']: 'rwei', self.page.el['table rec_email']: '<redacted-email>'},
                        {self.page.el['table rec_conf_name']: 'xjiang', self.page.el['table rec_email']: '<redacted-email>'}]
        for data in test_data:
            self.page.be.button(ui_name=self.page.el['button add_recipient']).click()
            self.table.set(value=data)
        org_ent = self.table.data()
        
        search_keys = ['rwei', 'xjiang']
        search_keys.append('\ue007')
        for key in search_keys:
            self.step.genStep('Input key "%s" in "%s" field.' % (key, self.page.el['inputbox search']))
            self.page.be.inputbox(ui_name=self.page.el['inputbox search'],
                                    section=self.page.be.icon(attr=self.page.el['section alarm_recipients']).xpath).set(key)
            self.step.genStep('Verify entries containing this key will be displayed.')
            exp_ent = org_ent if key == '\ue007' else [x for x in org_ent if key in x]
            cur_ent = self.table.data()
            self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_ent, exp_ent))
            assert_true(assertRecordsEqual(cur_ent, exp_ent))
        
    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
