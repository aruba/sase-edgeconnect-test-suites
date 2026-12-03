import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_manage_appliance_default_view,
    pytest.mark.sanity_test
]
class TestTunnelGroupstabManageApplianceDefaultView(unittest.TestCase):
    """
    Verify Tunnel Groups -->turn to manage appliace and tunnel group page default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.page = TunnelgroupsTab(False)
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.help_section = self.page.el['text title']

        self.el_section = self.page.be.icon(attr=self.page.el['icon whole_manage'],ignore_hidden = True).xpath

    def test_TunnelGroupstab_ManageAppliance_DefaultView(self):
        self.step.genStep("click link to open page : manage appliace and tunnel group")
        self.report.be.link(ui_name=self.report.el['link def_manage_app'],section=self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden=True).xpath).click(2)
        
        self.step.genStep("verify the title,inputbox is displayed ")
        assert_equal(self.page.be.icon(attr=self.report.el['icon title'],ignore_hidden=True,attr_partial=False,comment='Title').text, self.page.el['text title'])
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox search'],section=self.el_section).is_displayed())
        
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.page.be.dict_filter(self.page.el,['link def_','text def_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
        
        self.step.genStep("verify the button status")
        assert_true(self.page.be.button(ui_name=self.page.el['button setting']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button setting']).is_enabled())
        
        assert_true(self.page.be.button(ui_name=self.page.el['button create_over']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button create_over']).is_enabled())
        
        self.step.genStep("verify the help link")
        common_el = self.page.be.el['common_element']
        self.step.genStep("Verify the help link(%s) and help content are displayed." % common_el['text help'])
        self.step.genInfo("Verify the help link(%s) is displayed." % common_el['text help'])
        assert_true(self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.page.el['text def_title']).is_displayed())
            
        self.step.genInfo("Click the help link, and check the help content is displayed.")
        self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text def_title']).click()
        assert_true(self.page.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.page.el['text def_title']).is_displayed())
            
        self.step.genInfo("Click the help link, and check the help content is disappeared.")
        self.page.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.page.el['text def_title']).click()
        assert_false(self.page.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.page.el['text def_title']).is_displayed())
        
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table def_']).values())]
        self.act_hdrs = [[x for x in self.page.tb.header if x]]
        if [x for x in self.exp_hdrs if x]:
            for exp_hdr, act_hdr in zip(self.exp_hdrs,self.act_hdrs):
                self.step.genStep("Verify the table header is correct.")
                self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
                assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
