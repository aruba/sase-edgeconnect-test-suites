import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.loop_back,
    pytest.mark.test_loop_back_validation
]
class TestLoopBackValidation(unittest.TestCase):
    """
    VXOA-49403: [VXOA-Configuration-Loopback] Validation for the Add Interface dialog of the Loopback page
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfLoopback()

    def test_loop_back_validation(self):
        self.step.genStep('Add two new loopbacks.')
        self.page.addLoopbacks()
        self.page.be.button(ui_name=self.page.el['button refresh']).click(10)

        self.step.genStep("Click Add button")
        self.page.be.button(ui_name=self.page.el["button def_add"], section=self.page.el["text title"]).click()

        interface_sec = self.page.be.icon(attr=self.page.el["icon lookback_interface_dialog"]).xpath
        self.msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])

        lo = self.page.be.inputbox(ui_name=self.page.el["inputbox sub_lo"], seciton=interface_sec)
        self.step.genStep("Set the lo value to '1'")
        lo.set('1')

        self.step.genStep("Verify the error message is displayed.")
        time.sleep(0.5)
        assert_true(self.msg_bar.is_displayed())
        lo.set('')

        self.step.genStep("Set the lo value to '.'")
        lo.set('.')

        self.step.genStep("Verify the error message is displayed.")
        time.sleep(0.5)
        assert_true(self.msg_bar.is_displayed())

        self.step.genStep("Set the lo value to '2'")
        lo.set('2')

        ip = self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=3)
        mask = self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=4)
        self.step.genStep(("Set the IP/Mask value to '" + lab_credentials.get('ip_0013') + "/1'"))
        ip.set((lab_credentials.get('ip_0013')))
        mask.set('1')

        self.step.genStep("Verify the error message is displayed.")
        time.sleep(0.5)
        assert_true(self.msg_bar.is_displayed())
        ip.set('')
        mask.set('')

        self.step.genStep("Set the IP/Mask value to a Illegal format")
        ip.set(genRandomChar(length=4))
        mask.set(genRandomChar(length=1))

        self.step.genStep("Verify the error message is displayed.")
        time.sleep(0.5)
        assert_true(self.msg_bar.is_displayed())

    def tearDown(self):
        try:
            self.page.be.icon(attr=self.page.el['icon ui_close'], section=self.page.el['text sub_add_interface']).click(1)
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.page.el["text title"]).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
