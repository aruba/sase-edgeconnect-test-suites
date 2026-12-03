import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.gmsusermanuals,
    pytest.mark.test_gmsusermanuals_default_view
]
class TestGmsUserManualsDefaultView(unittest.TestCase):
    """
    Verify the default view of User Manuals
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_GmsUserManualsDefaultView(self):
        exp_url = self.drive_data["link"][0]
        self.sel = Sel()
        menu = Menu()
        self.step.genStep("Verify link can navigate to the correct page")
        menu.open(menu.be.el['gms_main_menu']['link support'],menu.be.el['gms_main_menu']['link user_manuals'])
        self.all_win = self.sel.getAllWindows() 
        self.sel.switchWindow(self.all_win[1])
        act_url = self.sel.currentURL()
        self.step.genInfo("Exp: %s, act: %s." % (exp_url, act_url))
        assert_equal(exp_url, act_url)
        
    def tearDown(self):
        try:
            self.sel.switchWindow(self.all_win[0])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
