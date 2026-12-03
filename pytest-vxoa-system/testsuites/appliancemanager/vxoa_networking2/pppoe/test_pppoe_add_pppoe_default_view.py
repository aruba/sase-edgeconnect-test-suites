import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_add_pppoe_default_view
]
class TestPppoeAddPppoeDefaultView(unittest.TestCase):
    """
    VXOA-28197 [VXOA-Configuration-PPPoE]The default view of Add PPPoE
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfPppoe()

    def test_pppoeAddPppoeDefaultView(self):
        self.step.genStep("Click the 'Add' button")
        self.page.be.button(ui_name=self.page.el['button def_add']).click(2)

        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.page.be.dict_filter(self.page.el,['checkbox a_p','inputbox a_p','select a_p','button a_p','text a_p']).items()):
            self.step.genInfo("val====%s." %val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, ignore_hidden=True, section=self.page.el['text a_p_add_pppoe'], axes='following-sibling').is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
