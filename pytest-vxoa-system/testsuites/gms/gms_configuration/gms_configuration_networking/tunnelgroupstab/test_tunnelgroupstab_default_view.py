import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_default_view,
    pytest.mark.sanity_test
]
class TestTunnelGroupstabDefaultView(unittest.TestCase):
    """
    Verify Tunnel Groups page default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.help_section = self.report.el['text title']
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath

    def test_TunnelGroupstab_DefaultView(self):
        self.step.genStep("verify the title,checkbox is displayed ")
        assert_equal(self.report.be.icon(attr=self.report.el['icon title'],ignore_hidden=True,attr_partial=False,comment='Title').text, self.report.el['text title'])
        
        assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'],section=self.el_section).is_displayed())
        
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el,['link def_','radiobutton def_','text def_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
        
        self.step.genStep("verify the button status")
        assert_true(self.report.be.button(ui_name=self.report.el['button save']).is_displayed())
        assert_false(self.report.be.button(ui_name=self.report.el['button save']).is_enabled())
        
        assert_true(self.report.be.button(ui_name=self.report.el['button cancel']).is_displayed())
        assert_false(self.report.be.button(ui_name=self.report.el['button cancel']).is_enabled())
        
        assert_true(self.report.be.button(ui_name=self.report.el['button setting']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button setting']).is_enabled())
        
        self.step.genStep("verify the help link")

        common_el = self.report.be.el['common_element']
        self.step.genStep("Verify the help link(%s) and help content are displayed." % common_el['text help'])
        self.step.genInfo("Verify the help link(%s) is displayed." % common_el['text help'])
        assert_true(self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text def_title']).is_displayed())
            
        self.step.genInfo("Click the help link, and check the help content is displayed.")
        self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text def_title']).click()
        assert_true(self.report.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.report.el['text def_title']).is_displayed())
            
        self.step.genInfo("Click the help link, and check the help content is disappeared.")
        self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text def_title']).click()
        assert_false(self.report.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.report.el['text def_title']).is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
