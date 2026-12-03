import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsMonitorUser,
    pytest.mark.monitoruser
]
class TestAccessListsMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to Access Lists page
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
            
    def test_accessListsMonitorUser(self):
        acl = Acl()
        orig_rest = applianceGet(RestURL.ACLS)
        self.step.genStep("Add an ACL and modify the entry")
        acl.be.button(ui_name=acl.el['button def_add_acl']).click()
        name = genRandomChar('alphabet',8)
        acl.be.inputbox(ui_name=acl.el['inputbox acl_name'], ignore_hidden=True).set(name)
        acl.be.button(ui_name=acl.el['button add']).click()
        acl.be.button(ui_name=acl.el['button def_add_entry']).click()
        acl.tb.set(value={acl.el['table hdr_prio']:random.randint(1,65534)})
        acl.be.button(ui_name=acl.el['button def_apply']).click()
        acl.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify alert message is displayed")
        assert_true(acl.be.text(ui_name=acl.el['text no_permission']).is_displayed())
        
        self.step.genStep("Verify the changes are not applied")
        assert_equal(orig_rest, applianceGet(RestURL.ACLS))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
