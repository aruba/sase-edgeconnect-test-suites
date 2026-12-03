import pytest
from api.common.apmgm_dependency import *
from datetime import timedelta,datetime

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.datetime,
    pytest.mark.test_datetime_conf_time
]
class TestDateTimeConfTime(unittest.TestCase):
    """
    Verify time displayed correctly after changing time
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.orig_rest = applianceGet(RestURL.DATETIME)
        self.dt = DateTime()
        self.dt.be.radiobutton(ui_name=self.dt.els['radiobutton def_manual'], ignore_hidden=True).set(True)
        self.time_delta = self.drive_data["time_delta"]

    def test_datetime_conf_time(self):
        for delta in self.time_delta:
            self.step.genStep("Change time for %s seconds" % delta)
            self.step.genStep("Get original date time")
            dt1 = self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_date'], ignore_hidden=True, section=self.dt.els['section date_time']).value
            dt2 = self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_time'], ignore_hidden=True, axes='following-sibling', section=self.dt.els['section date_time']).value
            orig_dt = datetime.strptime(dt1 + " " + dt2, "%Y/%m/%d %H:%M:%S")
            
            self.step.genStep("Calculating target time")
            td = timedelta(seconds = int(delta))
            target_time = orig_dt + td
            str_target_time = target_time.strftime('%H:%M:%S')
            str_target_date = target_time.strftime('%Y/%m/%d')
            
            self.step.genStep("Setting time to target time")
            self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_date'], ignore_hidden=True, section=self.dt.els['section date_time']).set(str_target_date)
            self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_time'], ignore_hidden=True, axes='following-sibling', section=self.dt.els['section date_time']).set(str_target_time)
            self.dt.be.button(ui_name=self.dt.els['button apply']).click()
            self.dt.waitWaitingDialogInvisiable()
            
            Logout().logout()
            assert_true(Login().login())
            self.dt.menu.select()
            self.step.genStep("Getting system time again")
            dt1 = self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_date'], ignore_hidden=True, section=self.dt.els['section date_time']).value
            dt2 = self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_time'], ignore_hidden=True, axes='following-sibling', section=self.dt.els['section date_time']).value
            sys_dt_new = datetime.strptime(dt1 + " " + dt2, "%Y/%m/%d %H:%M:%S")

            self.step.genStep("Comparing new target time and new system time")
            assert_true( abs(target_time - sys_dt_new) < timedelta(seconds = 90))

    def tearDown(self):
        try:
            data = {"ntp":self.orig_rest['ntp'],"timeTmp":{"zone":self.orig_rest['timeTmp']['zone']}}
            appliancePost(RestURL.DATETIME, data)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
