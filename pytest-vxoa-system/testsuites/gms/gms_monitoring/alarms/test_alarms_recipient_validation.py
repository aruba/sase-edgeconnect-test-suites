import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_recipient_validation
]
class TestAlarmsRecipientValidation(unittest.TestCase):
    """
    sel-1121:Verify validation for alarm recipients
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = AlarmTab()
        self.menu = Menu()
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])

    def test_alarmsRecipientValidation(self):
        self.step.genStep("Click '{}' button without '{}'.".format(self.page.el['button save'], self.page.el['table rec_conf_name']))
        self.page.be.button(ui_name=self.page.el['button def_alarm_recipient']).click(3)
        self.page.be.button(ui_name=self.page.el['button add_recipient']).click()
        self.page.be.button(ui_name=self.page.el['button save']).click()
        assert_true(self.page.be.text(ui_name=self.page.el['text conf_name_empty']).is_displayed())
        
        self.table = self.page.tb(index=self.page.el['table rec_conf_name'],
                                table=self.page.be.icon(attr=self.page.el['section alarm_recipients']).xpath)
        
        self.table.set(value={self.page.el['table rec_conf_name']: 'aaa'})
        test_data = self.drive_data['invalid_email']
        self.step.genStep("{}".format(test_data))
        for v in test_data:
            self.table.set(value={self.page.el['table rec_email']: v})
            self.page.be.button(ui_name=self.page.el['button save']).click()
            assert_true(self.page.be.text(ui_name=self.page.el['text email_empty']).is_displayed())
            self.page.be.button(ui_name='Close',section=("xpath","/descendant::*[./textarea and .//button[.//text()[normalize-space() = 'Close']]]")).click()
        
    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
