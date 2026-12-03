import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.loop_back,
    pytest.mark.test_loop_back_add_interface_default_view
]
class TestLoopbackAddInterfaceDefaultView(unittest.TestCase):
    """
    VXOA-49404: [VXOA-Configuration-Loopback] Verify the default view of the Add Interface dialog is displayed properly
    author: jlin
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfLoopback()

    def test_loop_back_add_interface_default_view(self):
        self.step.genStep("Click Add button")
        self.page.be.button(ui_name=self.page.el["button def_add"], section=self.page.el["text title"]).click()

        self.verifyAllTextElements()
        self.verifyAddAndCancelButton()
        self.verifyDropDownList()

        self.step.genStep("Verify dialog can be closed.")
        self.page.be.icon(attr=self.page.el['icon ui_close'], section=self.page.el['text sub_add_interface']).click(1)
        assert_false(self.page.be.icon(attr=self.page.el['icon ui_close'], attr_partial=False).is_displayed())

    def verifyAllTextElements(self):
        self.step.genStep("Verify all elements are displayed.")
        for key, val in list(self.page.be.dict_filter(self.page.el, [' sub_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            try:
                assert_true(self.page.be.auto_detect(element_type=key, ui_name=val).is_displayed())
            except Exception:
                assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, axes='following').is_displayed())

    def verifyAddAndCancelButton(self):
        self.step.genStep("Verify '%s' button is disabled." % self.page.el['button sub_add'])
        assert_false(self.page.be.icon(attr=self.page.el['icon btn_add']).is_enabled())
        self.step.genStep("Verify '%s' button is disabled." % self.page.el['button sub_cancel'])
        assert_true(self.page.be.icon(attr=self.page.el['icon btn_cancel']).is_enabled())

    def verifyDropDownList(self):
        self.step.genStep("Verify the drop down list value is displayed properly.")
        admin = ['up', 'down']
        label = list(self.page.getLanInterfaceLabels().values())
        label.append('NONE')
        zone = [x['name'] for x in list(self.page.getZones().values())]
        zone.append('Default')
        assert_equal(sorted(admin), sorted(self.page.be.select(ui_name=self.page.el['select sub_admin']).options))
        assert_equal(sorted(label), sorted(self.page.be.select(ui_name=self.page.el['select sub_label'], num=2).options))
        assert_equal(sorted(zone), sorted(self.page.be.select(ui_name=self.page.el['select sub_zone'], num=3).options))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
