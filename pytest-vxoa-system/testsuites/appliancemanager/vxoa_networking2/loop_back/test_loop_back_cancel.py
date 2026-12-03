import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.loop_back,
    pytest.mark.test_loop_back_cancel
]
class TestLoopBackCancel(unittest.TestCase):
    """
    VXOA-49401: [VXOA-Configuration-Loopback] Verify the Cancel button in the Loopback page works well
    author: jlin
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfLoopback()

    def test_loop_back_cancel(self):
        self.step.genStep("Get the original table data")
        org_data = self.page.tb.data()

        self.step.genStep("Click the Add button")
        self.page.be.button(ui_name=self.page.el["button def_add"], section=self.page.el["text title"]).click()

        self.step.genStep("Add a new interface")
        interface_sec = self.page.be.icon(attr=self.page.el["icon lookback_interface_dialog"]).xpath
        self.page.be.inputbox(ui_name=self.page.el["inputbox sub_lo"], seciton=interface_sec).set('1')
        # IP input
        self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=3).set((lab_credentials.get('ip_0013')))
        # Mask input
        self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=4).set('1')
        self.page.be.icon(attr=self.page.el['icon btn_add']).click()

        self.step.genStep("Get the changed table data")
        changed_data = self.page.tb.data()

        self.step.genStep("Verify the table data are changed.")
        assert_false(org_data == changed_data)

        self.step.genStep("Click on Cancel button.")
        self.page.be.button(ui_name=self.page.el["button def_cancel"], section=self.page.el["text title"]).click()

        self.step.genStep("Verify the table data are restored.")
        restore_data = self.page.tb.data()
        assert_equal(org_data, restore_data)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
