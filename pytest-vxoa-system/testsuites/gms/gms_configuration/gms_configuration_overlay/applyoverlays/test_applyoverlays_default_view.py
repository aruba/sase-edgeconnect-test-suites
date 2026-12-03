import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.applyoverlays,
    pytest.mark.test_applyoverlays_default_view,
    pytest.mark.sanity_test
]
class TestApplyOverlaysDefaultView(unittest.TestCase):
    """
    Verify Apply overlays default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = ApplyOverlays()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.help_section = self.report.el['text def_title']
        self.help_link = True
        self.page = BusinessIntentOverlaysTab()

    def test_ApplyOverlays_DefaultView(self):
        self.step.genStep("verify the title,inputbox,link is displayed ")
        assert_equal(self.report.be.icon(attr=self.report.el['icon title'],ignore_hidden=True,attr_partial=False,comment='Title').text, self.report.el['text def_title'])
        
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section=self.report.be.icon(attr=self.report.el['icon over_contain'])).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text def_over'],section=self.report.be.icon(attr=self.report.el['icon inline_con'])).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text sel_app'],section=self.report.be.icon(attr=self.report.el['icon over_contain'])).is_displayed())

        assert_true(self.report.be.link(ui_name=self.report.el['link widget_edit_over']).is_displayed())
        
        self.step.genStep("verify the button status")
        assert_true(self.report.be.button(ui_name=self.report.el['button create_over']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button create_over']).is_enabled())
        
        self.step.genStep("Verify the {0} table header is correct.".format(self.report.el['text def_title']))
        exp_hdr = list(self.report.be.dict_filter(self.report.el, ['table ']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
        self.step.genStep("verify the help link")
        if self.help_link:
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
            
        self.step.genStep("click the link and check the turned page")
        
        #Verify the widget link work properly.
        tabnav = TabNav()
        self.step.genStep("Click '%s' link." % self.report.el['link widget_edit_over'])
        self.report.be.link(ui_name=self.report.el['link widget_edit_over']).click(10)
        
        self.step.genInfo("Verify only one '%s' tab is opened." % self.page.menu_nav[1])
        opened_tabs = tabnav.openedTabs()
        self.step.genInfo("Navigation: %s" % opened_tabs)
        assert_true(self.page.menu_nav[1] in opened_tabs)
        assert_equal(opened_tabs.count(self.page.menu_nav[1]),1)
        
        self.step.genInfo("Verify '%s' tab is navigated." % self.page.menu_nav[1])
        assert_equal(tabnav.activeTab(), self.page.menu_nav[1])
        
        self.page.be.icon(attr=self.page.el['icon close_bt'],ignore_hidden = True).click(1)
        time.sleep(3)
        
        self.step.genStep("turn to page into apply overlays and click 'create overlay'")
        self.report.be.button(ui_name=self.report.el['button create_over'],section=self.report.be.icon(attr=self.report.el['icon inline_con'],ignore_hidden=True).xpath).click(1)
        
        self.step.genInfo("Verify only one '%s' tab is opened." % self.page.menu_nav[1])
        opened_again_tabs = tabnav.openedTabs()
        
        self.step.genInfo("Navigation: %s" % opened_again_tabs)
        assert_true(self.page.menu_nav[1] in opened_again_tabs)
        assert_equal(opened_again_tabs.count(self.page.menu_nav[1]),1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
