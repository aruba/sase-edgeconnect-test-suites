import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awart,
    pytest.mark.TestWCCPMonitorUser
]
class TestWCCPMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to WCCP page
    author: yizhang
    """
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
        
    def test_WCCPMonitorUser(self):
        wccp = WCCP()
        self.step.genStep('Record current settings.')
        c_settings = [wccp.be.checkbox(ui_name=wccp.el['checkbox def_enable_wccp']).value, wccp.tb.data()]
        
        self.step.genStep('Make changes to these settings.')
        wccp.be.checkbox(ui_name=wccp.el['checkbox def_enable_wccp']).set(not c_settings[0])
        wccp.be.button(ui_name=wccp.el['button def_add_sg']).click()
        
        self.step.genStep('Click on Apply button.')
        wccp.be.button(ui_name=wccp.el['button def_apply']).click()
        wccp.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify message "%s" is displayed.' % wccp.be.el['common_element']['text no_permission'])
        assert_true(wccp.be.text(ui_name=wccp.be.el['common_element']['text no_permission']).is_displayed())
        
        self.step.genStep('Refresh the page, verify the settings are not changed.')
        Sel().refresh()
        time.sleep(5)
        assert_equal(wccp.be.checkbox(ui_name=wccp.el['checkbox def_enable_wccp']).value, c_settings[0])
        assert_true(assertRecordsEqual(wccp.tb.data(), c_settings[1]))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
