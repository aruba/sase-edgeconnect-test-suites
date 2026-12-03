import pytest
from api.common.gms_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.common_tg,
    pytest.mark.test_template_groups_help
]
class TestTemplateGroupsHelp(unittest.TestCase):
    """
    Verify the help content of all templates will be displayed after clicking help link.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def __verify(self, temp_name=None):
        section = self.tg.be.icon(attr=self.el['icon temp_content'],comment='temp content').xpath if temp_name else self.tg.be.icon(attr=self.el['icon temp_control_panel'],comment='temp control panel').xpath
        help_icon = self.tg.be.text(ui_name=self.tg.be.el['common_element']['text help'],section=section)
        help_content = self.tg.be.icon(attr=self.tg.be.el['common_element']['icon help_content'],section=section,comment='Help content')
        self.step.genInfo("Verify the help link(?) is displayed.")
        assert_true(help_icon.is_displayed())
        
        self.step.genInfo("Click the help link, and check the help content is displayed.")
        help_icon.click(1)
        assert_true(help_content.is_displayed())
        
        self.step.genInfo("Click the help link, and check the help content is disappeared.")
        help_icon.click(1)
        assert_false(help_content.is_displayed())
    
    def test_templateGroupsHelp(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
        self.el = self.tg.be.el["gms_templates"]
        self.step.genStep("Verify the help link in template control panel")
        self.__verify()
        
        tg_names = self.tg.be.dict_filter(self.el,["link tn_"])
        self.step.genInfo("Current templates' name: %s" % list(tg_names.values()))
        for name in list(tg_names.values()):
            self.step.genStep("Verify the help link in '%s' template" % name)
            self.tg.switchTemplate(name)
            self.__verify(name)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
