import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.usermanualsview,
    pytest.mark.test_support_user_manuals_default_view
] 
class testSupportUserManualsDefaultView(unittest.TestCase):
    """
    Verify the default view of User Manuals is correct
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.pl = Supportusermanuals()
        
    def test_supportUserManualsDefaultView(self):
        exp_url = self.drive_data["user_manuals_link"]
        self.sel = Sel()
        self.all_win = self.sel.getAllWindows() 
        self.sel.switchWindow(self.all_win[1])
        act_url = self.sel.currentURL()
        self.step.genInfo("Exp: %s, act: %s." % (exp_url, act_url))
        assert_true(act_url in exp_url)
        
    def tearDown(self):
        try:
            self.sel.switchWindow(self.all_win[0])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
