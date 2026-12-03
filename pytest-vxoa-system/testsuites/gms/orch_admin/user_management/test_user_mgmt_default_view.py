import pytest
from api.common.gms_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.usermanagement,
    pytest.mark.test_user_mgmt_default_view,
    pytest.mark.sanity_test
]
class TestUserMgmtDefaultView(unittest.TestCase):
    """
    Verify the default view of User Management
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        time.sleep(15)
        self.menu = Menu()
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_user_management'])

    def test_userMgmtDefaultView(self):
        um = UserManagement()
        um.waitWaitingDialogInvisiable()
        self.step.genStep("Verify the title is '%s'." % self.menu.el['link ga_user_management'])
        assert_equal(um.be.icon(attr=um.el['icon title'],attr_partial=False,comment='Title',ignore_hidden=True).text,self.menu.el['link ga_user_management'])
        
        self.step.genStep("Verify all elements are displayed.")
        for target in list(um.be.dict_filter(um.el,'button').values()):
            self.step.genInfo("Verify '%s' is displayed." % target)
            assert_true(um.be.button(ui_name=target).is_displayed())
            if target == um.el['button add_new_user'] or target == um.el['button close']:
                self.step.genInfo("Verify '%s' is enabled." % target)
                assert_true(um.be.button(ui_name=target).is_enabled())
            else:
                self.step.genInfo("Verify '%s' is disabled." % target)
                assert_false(um.be.button(ui_name=target).is_enabled())
        
        self.step.genStep("Verify the 'admin' user is in the user table.")
        assert_true(self.drive_data['admin_profile'] in um.tb.data(columns=[um.el['table username'],um.el['table firstname'],um.el['table status'],um.el['table role']]))
        
        self.step.genStep("Verify the 'admin' user can not be deleted.")
        um.tb.select(row=self.drive_data['admin_profile'][0],column='')
        assert_true(self.drive_data['admin_profile'] in um.tb.data(columns=[um.el['table username'],um.el['table firstname'],um.el['table status'],um.el['table role']]))
        
        um.be.button(ui_name=um.el['button close']).click(1)
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
