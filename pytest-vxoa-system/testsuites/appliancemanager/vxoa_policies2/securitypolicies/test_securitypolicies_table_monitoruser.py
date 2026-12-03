import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.securitypolicies,
    pytest.mark.test_securitypolicies_table_monitoruser,
    pytest.mark.monitoruser
]
class TestSecuritypoliciesTableMonitoruser(unittest.TestCase):
    """
    VXOA-45013: [VXOA-Configuration-Security Policies] Verify monitor user can not apply any changes to Security Policies page
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
        self.page = ConfSecurityPolicies()
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()))

    def test_securitypolicies_table_monitoruser(self):
        self.step.genStep('Click Table View tab.')
        self.page.be.button(ui_name=self.els["button def_table_view"]).click()
        self.org_data = applianceGet(self.page.rest)

        self.step.genStep("Add a new rule")
        self.page.be.button(ui_name=self.els['button add_rule']).click()

        self.step.genStep("Click Apply")
        self.grid_sec = self.page.be.icon(attr=self.page.el['icon grid_view_container']).xpath
        self.page.be.button(ui_name=self.els["button apply"], section=self.grid_sec).click()

        self.step.genStep("Verify alert '%s' is displayed" % self.els["text alert_no_permission"])
        assert_true(self.page.be.text(ui_name=self.els["text alert_no_permission"]).is_displayed())

        self.step.genStep("Verify changes are not applied")
        self.cur_data = applianceGet(self.page.rest)
        assert_equal(self.org_data, self.cur_data)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


