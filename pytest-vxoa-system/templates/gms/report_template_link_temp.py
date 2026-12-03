from api.common.gms_dependency import *

class ReportTemplateLinkTemp(object):
    """
    Steps of this template:
    1. Click the template link(variable name:'text def_link_template') in the page.
    2. Verify the 'Templates' tab is opened and selected, verify the corresponding template is selected.
    3. Switch to the report tab and click the template link again.
    4. Verify the 'Templates' tab is opened and selected, and there is only one 'Templates' tab in the navigation.
    
    author: wchen
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        #Define the expected template name
        self.temp = None
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()
        self.tg = TemplateGroups()
        self.head_bar_sec = None
        self.init()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
    
    def reportTemplateLinkTemp(self):
        self.before()
        tabnav = TabNav()
        
        self.step.genStep("Click '%s' link." % self.report.el['text def_link_template'])
        self.report.be.text(ui_name=self.report.el['text def_link_template'], section=self.head_bar_sec).click(10)
        
        self.step.genInfo("Verify only one '%s' tab is opened." % self.tg.menu_nav[1])
        opened_tabs = tabnav.openedTabs()
        self.step.genInfo("Navigation: %s" % opened_tabs)
        assert_true(self.tg.menu_nav[1] in opened_tabs)
        assert_equal(opened_tabs.count(self.tg.menu_nav[1]),1)
        
        self.step.genInfo("Verify '%s' tab is navigated." % self.tg.menu_nav[1])
        assert_equal(tabnav.activeTab(), self.tg.menu_nav[1])

        self.step.genInfo("Verify %s Template is selected." % self.temp)
        assert_equal(self.tg.activeTemplate(),self.temp)
        
        self.step.genInfo("Click on button Cancel to revert the change.")
        self.report.be.button(ui_name=self.report.be.el['gms_templates']['button cancel']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Switch to '%s' tab." % self.report.menu_nav[1])
        tabnav.switch(self.report.menu_nav[1])
        
        self.step.genStep("Click '%s' link." % self.report.el['text def_link_template'])
        self.report.be.text(ui_name=self.report.el['text def_link_template'], section=self.head_bar_sec).click(10)
        
        self.step.genStep("Verify only one '%s' tab is displayed." % self.tg.menu_nav[1])
        opened_tabs = tabnav.openedTabs()
        self.step.genInfo("Navigation: %s" % opened_tabs)
        assert_true(self.tg.menu_nav[1] in opened_tabs)
        assert_equal(opened_tabs.count(self.tg.menu_nav[1]),1)
        
        self.step.genInfo("Click on button Cancel to revert the change.")
        self.report.be.button(ui_name=self.report.be.el['gms_templates']['button cancel']).click()
        self.report.waitWaitingDialogInvisiable()
        self.after()
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
