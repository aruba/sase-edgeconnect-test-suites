import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_recipient_add_edit_del
]
class TestAlarmsRecipientAddEditDel(unittest.TestCase):
    """
    sel-1114:Verify the alarm recipients can be added/edited/deleted in Alarms tab.
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = AlarmTab()
        self.menu = Menu()
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])

    def __verifyDBUIdata(self):
        alarm_rec = selAlarmRecipient()
        self.step.genStep("get the database: %s" % alarm_rec)
        ui_data = self.table.data(columns = [self.page.el['table rec_group'],''],included=False)
        assert_true(assertRecordsEqual(ui_data, alarm_rec))

    def __verifyMessage(self):
        self.page.be.button(ui_name=self.page.el['button save']).click(1)
        self.page.waitWaitingDialogInvisiable(10)
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_true(msg_bar.text in [self.page.el['text successful_msg'],self.page.el['text alarm_rec_msg'],self.page.el['text alarm_rec_upd_msg']])

    def test_alarmsRecipientAddEditDel(self):
        self.step.genStep("Add a new entry.")
        self.page.be.button(ui_name=self.page.el['button def_alarm_recipient']).click(3)

        self.table = self.page.tb(index=self.page.el['table rec_conf_name'],
                                table=self.page.be.icon(attr=self.page.el['section alarm_recipients']).xpath)
        self.table.delete()
        self.page.be.button(ui_name=self.page.el['button add_recipient'],section=self.page.el['text alarm_recipients'],ignore_hidden = True).click()
        self.table.set(value={self.page.el['table rec_conf_name']: genRandomChar(str_type = "alphabet",length=4), self.page.el['table rec_email']:self.drive_data["alarm_rec_email"][0]})
        self.table.set(row=1,value={self.page.el['table rec_critical']: True, self.page.el['table rec_major']: False, self.page.el['table rec_minor']: False, self.page.el['table rec_warning']: False})

        self.step.genStep('Save settings and verify the message.')
        self.__verifyMessage()

        self.step.genStep("Verify the new data has been added into database")
        self.__verifyDBUIdata()

        self.step.genStep("Update the new entry.")
        self.table.select(row=1)
        self.table.set(value = {self.page.el['table rec_conf_name']: genRandomChar(str_type = "alphabet",length=4), self.page.el['table rec_email']: self.drive_data["alarm_rec_email"]})
        self.__verifyMessage()
        time.sleep(3)
        self.step.genStep("Verify the editable data has been updated into database")
        self.__verifyDBUIdata()

        self.step.genStep("delete one entry.")
        self.page.be.icon(attr=self.page.el['icon alarm_rec_x'],ignore_hidden=True,section=self.page.el['text alarm_recipients'] ).click()
        self.__verifyMessage()
        time.sleep(3)
        self.step.genStep("Verify data has been deleted in database")
        self.__verifyDBUIdata()

    def tearDown(self):
        try:
            self.table.delete()
            self.page.be.button(ui_name=self.page.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
