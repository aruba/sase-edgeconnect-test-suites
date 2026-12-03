import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.datetime,
    pytest.mark.test_datetime_monitoruser,
    pytest.mark.monitoruser
]
class TestDateTimeMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to Date/Time page
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
            
    def test_dateTimeMonitorUser(self):
        dt = DateTime()
        self.step.genStep("Verify default view for monitor user")
        for key,name in list(dt.be.dict_filter(dt.els, ['select', 'button', 'radiobutton', 'inputbox']).items()):
            assert_true(dt.be.auto_detect(element_type=key, ui_name=name).is_displayed())
        assert_equal(dt.tb.header, [dt.els['table hdr_server'], dt.els['table hdr_version'], ''])
        assert_true(dt.be.button(ui_name=dt.els['button def_add']).is_enabled())
        assert_false(dt.be.button(ui_name=dt.els['button apply']).is_enabled())
        assert_false(dt.be.button(ui_name=dt.els['button cancel']).is_enabled())
        
        self.step.genStep("Get original ntp server lists from rest api")
        orig_server = dt.parseDateTimeRest()['server']
        
        self.step.genStep("Modify 'NTP Servers' fields")
        dt.be.radiobutton(ui_name=dt.els['radiobutton def_ntp'], ignore_hidden=True).set(True)
        if len(dt.tb.data()) == 0:
            dt.be.button(ui_name=dt.els['button def_add']).click()
        ip = genIpAddr()[0]
        dt.tb.set(row=1, value={dt.els['table hdr_server']: ip})
        
        self.step.genStep("Click Apply button and verify message")
        dt.be.button(ui_name=dt.els['button apply']).click(1)
        dt.waitWaitingDialogInvisiable()
        assert_true(dt.be.icon(attr=dt.be.el['common_element']['icon global_msg']).is_displayed())
        assert_equal(dt.be.icon(attr=dt.be.el['common_element']['icon global_msg']).text, dt.be.el['common_element']['text no_permission'])
        
        self.step.genStep("Verify rest api")
        curr_server = dt.parseDateTimeRest()['server']
        assert_true(assertRecordsEqual(orig_server, curr_server))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
