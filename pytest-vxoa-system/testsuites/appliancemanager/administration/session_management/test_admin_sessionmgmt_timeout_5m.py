import pytest
from api.common.apmgm_dependency import *
import time

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SessionMgmt,
    pytest.mark.test_admin_sessionmgmt_timeout_5m
]
class TestWebTimeout5m(unittest.TestCase):
    """
    Verify Inactivity Timeout setting 5 minutes
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.admweb = AdminSessionMgmt()
        self.app = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.app)

    
    def test_webTimeout5m(self):
        els = self.admweb.el
        self.step.genStep("Set Inactivity Timeout to 5 minutes")
        self.admweb.be.inputbox(ui_name=els['inputbox al']).set('5')
        self.admweb.be.button(ui_name=els['button def_apply']).click(1)
        self.step.genStep("Waiting for 8 minutes")
        '''
        bug 24907 comment #1
        I looked at the code. We do strict "greater than check". So if session timeout 
        is 5 minutes, our idle counter has to be greater than 5 minutes (not greater 
        than or equal to). Then node.js itself polls every minute to detect this. So it 
        can be at worst 2+ minutes off - but less than 3 minutes from the advertised 
        time. So let us leave this as is and change the test.
        '''
        time.sleep(8*60)
        self.step.genStep("Verify user is redirected to Login page")

        assert_true(self.admweb.be.button(ui_name = self.admweb.be.el['vxoa_login']["button login"], ignore_hidden = True).is_displayed())
    
    def tearDown(self):
        try:
            self.spsession.execute("web auto-logout 30")
            self.spsession.execute("write memory")
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
