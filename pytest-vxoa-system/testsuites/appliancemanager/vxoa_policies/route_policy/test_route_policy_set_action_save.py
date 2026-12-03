import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_set_action_save
]
class TestRoutePolicySetActionSave(unittest.TestCase):
    """
    VXOA-44710: [VXOA-Configuration-Route-Policies] Verify the Save button is work wells in Set Action dialog
    author: jlin
    """

    def setUp(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = Route()

    def test_route_policy_set_action_save(self):
        self.step.genStep("Click Add button.")
        self.page.be.button(ui_name=self.page.el['button def_add_entry']).click()

        self.step.genStep("Open Set Action dialog.")
        self.page.tb.select(row=1, column=self.page.el['table hdr_dest'])
        self.sec_action = self.page.be.icon(attr=self.page.el['icon act_dialog']).xpath

        self.step.genStep("Change the settings in Set Action dialog.")
        # self.page.be.select(ui_name=self.page.el["select set_dest"], section=self.sec_action)
        # self.page.be.select(ui_name=self.page.el["select set_dest"], section=self.sec_action, num=2)
        path_type = self.page.be.select(ui_name=self.page.el["select set_dest"], section=self.sec_action, num=3)
        path = self.page.be.select(ui_name=self.page.el["select set_dest"], section=self.sec_action, num=4)
        fallback = self.page.be.select(ui_name=self.page.el["select set_dest"], section=self.sec_action, num=5)
        path_type.set(random.choice(path_type.options))
        path.set(random.choice(path.options))
        fallback.set(random.choice(fallback.options))
        dialog_ui = self.page.be.icon(attr=self.page.el['icon rmse'], num=2).loc.text

        self.step.genStep("Click Save button")
        self.page.be.button(ui_name=self.page.el["button set_save"], section=self.sec_action).click(1)

        self.step.genStep("Verify the settings are consistent with the column Set Action.")
        ui_data = self.page.tb.select(row=1, column=self.page.el["table hdr_dest"], click=None)['loc'].text
        assert_equal(dialog_ui, ui_data)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


