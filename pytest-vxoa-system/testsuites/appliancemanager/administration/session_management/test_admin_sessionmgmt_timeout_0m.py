import pytest
from api.common.apmgm_dependency import *
import time

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SessionMgmt,
    pytest.mark.adminwebTC_02
]
class TestWebTimeout0(unittest.TestCase):
    """
    Verify Inactivity Timeout setting 0 minutes
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.admweb = AdminSessionMgmt()
    
    def test_webTimeout0(self):
        els = self.admweb.el
        self.step.genStep("Set Inactivity Timeout to 5 minutes")
        self.admweb.be.inputbox(ui_name=els['inputbox al']).set('5')
        self.admweb.be.button(ui_name=els['button def_apply']).click(1)
        time.sleep(60)
        self.step.genStep("Set Inactivity Timeout to 0 minute")
        self.admweb.be.inputbox(ui_name=els['inputbox al']).set('0')
        self.admweb.be.button(ui_name=els['button def_apply']).click(1)
        self.step.genStep("Waiting for 6 minutes")
        time.sleep(6*60)
        self.step.genStep("Verify user still is login and can click logout to logout")
        assert_true(Logout().logout())
    
    def tearDown(self):
        Sel().quit() 
