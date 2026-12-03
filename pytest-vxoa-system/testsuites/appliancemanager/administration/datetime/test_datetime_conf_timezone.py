import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.datetime,
    pytest.mark.test_datetime_conf_timezone
]
class TestDateTimeConfTimezone(unittest.TestCase):
    """
    Verify time displayed correctly after changing timezone
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.dt = DateTime()
        self.tz_setto = self.drive_data["tz_setto"]
        self.sel = Sel()
        
    def test_datetime_conf_timezone(self):
        self.step.genStep("Get original timezone")
        self.orig_tz_header = self.dt.getSystemDatetime()["timezone"]
        
        self.step.genStep("Verify the default timezone option")
        self.orig_tz_select = self.dt.be.select(ui_name=self.dt.els['select def_timezone']).value
        assert_true(self.orig_tz_select in self.orig_tz_header)
        
        if self.orig_tz_select == self.tz_setto[0]:
            target_tz = self.tz_setto[1]
        else:
            target_tz = self.tz_setto[0]
        self.step.genStep("Change to target timezone %s" % target_tz)
        self.dt.be.select(ui_name=self.dt.els['select def_timezone']).set(target_tz)
        self.dt.be.button(ui_name=self.dt.els['button apply']).click(30)
        self.sel.driver.delete_all_cookies()
        
        self.step.genStep("Re-login")
        assert_true(Login().login())
        self.dt = DateTime()
        
        self.step.genStep("Get timezone from system time info")
        tz_header = self.dt.getSystemDatetime()["timezone"]
        self.step.genInfo("Current system timezone: %s" % tz_header)
        assert_true(target_tz in tz_header)
        
        self.step.genStep("Verify the timezone option")
        tz_select = self.dt.be.select(ui_name=self.dt.els['select def_timezone']).value
        assert_equal(tz_select, target_tz)
        assert_true(target_tz in tz_header)
        
    def tearDown(self):
        try:
            if self.orig_tz_select != self.dt.be.select(ui_name=self.dt.els['select def_timezone']).value:
                ntp_server = self.drive_data["NTP_server"][0]
                data = {"timeTmp":{"zone":self.orig_tz_select},"ntp":{"enable":True,"server":{"address":{ntp_server:{"self":ntp_server,"enable":True,"prefer":False,"version":4}}}}}
                appliancePost(RestURL.DATETIME, data)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
