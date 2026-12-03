import pytest
from api.common.apmgm_dependency import *
from datetime import date, timedelta

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.datetime,
    pytest.mark.test_datetime_conf_date
]
class TestDateTimeConfDate(unittest.TestCase):
    """
    Verify date displayed correctly after changing date
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.dt = DateTime()
        self.orig_rest = applianceGet(RestURL.DATETIME)
        self.dt.be.radiobutton(ui_name = self.dt.els['radiobutton def_manual']).set(True)
        self.days_delta = self.drive_data["days_delta"]

    def test_datetime_conf_date(self):
        for delta in self.days_delta:
            self.step.genStep("Change date for %s days" % delta)
            self.step.genStep("Getting date")
            self.orig_date = self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_date'], ignore_hidden=True).value
            yyyy, mm, dd = self.orig_date.split('/')
            orig_date = date(int(yyyy), int(mm), int(dd))

            self.step.genStep("Calculating target date")
            td = timedelta(days = int(delta))
            target_date = orig_date + td
            str_target_date = target_date.strftime('%Y/%m/%d')

            self.step.genStep("Setting date to target date")
            self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_date'], ignore_hidden=True).set(str_target_date)
            self.dt.be.button(ui_name=self.dt.els['button apply']).click()
            self.dt.waitWaitingDialogInvisiable()
            
            Logout().logout()
            assert_true(Login().login())
            self.dt.menu.select()
            self.step.genStep("Getting new date")
            curr_date = self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_date'], ignore_hidden=True).value
            self.step.genInfo("Current date is %s" % curr_date)

            self.step.genStep("Comparing target date with current date and system date")
            assert_equal(str_target_date, curr_date)

    def tearDown(self):
        try:
            data = {"ntp":self.orig_rest['ntp'],"timeTmp":{"zone":self.orig_rest['timeTmp']['zone']}}
            appliancePost(RestURL.DATETIME, data)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
