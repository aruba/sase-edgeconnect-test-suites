import pytest
from api.common.apmgm_dependency import *
from datetime import timedelta,datetime

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.datetime,
    pytest.mark.test_datetime_ntp_version4
]
class TestDateTimeNTPVersion4(unittest.TestCase):
    """
    Verify appliance can get correct time from NTP server with version 4.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.dt = DateTime()
        self.NTP_server = self.drive_data["NTP_server"][0]
        
    def __verify_time(self):
        rest = applianceGet(RestURL.DATETIME)
        new_time = rest['currentTime']/1000
        ntp_secs = getUTCTime(self.NTP_server)
        threshold_early = ntp_secs - 15
        threshold_late = ntp_secs + 15
        self.step.genInfo("threshold_early: %s. current: %s. threshold_late: %s." % (threshold_early,new_time, threshold_late))
        return threshold_early <= new_time <= threshold_late
        
    def test_datetime_ntp_version4(self):
        sys_dt = self.dt.getSystemDatetime()
        orig_dt = datetime.strptime(sys_dt['date'] + " " + sys_dt['time'], "%Y/%m/%d %H:%M:%S")
        td = timedelta(seconds = 3600)
        target_time = orig_dt + td
        self.step.genStep("Set the wrong time")
        str_target_time = target_time.strftime('%H:%M:%S')
        str_target_date = target_time.strftime('%Y/%m/%d')
        self.dt.be.radiobutton(ui_name=self.dt.els['radiobutton def_manual'], ignore_hidden=True).set(True)
        self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_date'], ignore_hidden=True, section=self.dt.els['section date_time']).set(str_target_date)
        self.dt.be.inputbox(ui_name=self.dt.els['inputbox def_time'], ignore_hidden=True, axes='following-sibling', section=self.dt.els['section date_time']).set(str_target_time)
        self.dt.be.button(ui_name=self.dt.els['button apply']).click()
        self.dt.waitWaitingDialogInvisiable()
        self.step.genStep("Verify the wrong time")
        assert_false(self.__verify_time())
        
        self.step.genStep("Set a correct NTP server with version 4")
        self.dt.be.radiobutton(ui_name=self.dt.els['radiobutton def_ntp'], ignore_hidden=True).set(True)
        self.dt.tb.delete()
        self.dt.be.button(ui_name=self.dt.els['button def_add']).click()
        self.dt.tb.set(value=[self.NTP_server,'4'])
        self.dt.be.button(ui_name=self.dt.els['button apply']).click()
        self.dt.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify the time can be synced.")
        for i in range(12):
            if self.__verify_time():
                break
            else:
                time.sleep(10)
        assert_true(i < 11, "The system didn't get correct time from ntp server, please check.")
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
