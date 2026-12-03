from api.common.gms_dependency import *

class ReportDefaultViewTemp(object):
    """
    Steps of this template:
    1. Verify page title.
    2. Verify default elements are displayed(The variable names of default element in UIElements.conf which are include 'def_' key word).
        If you define the button status in 'self.exp_btn_status', this template will verify the status also.
    3. For the report page, this template will verify "Refresh from appliance" link if it is existed.
    4. Select an appliance and verify the table header(The variable names with 'table ' key word in UIElements.conf).
    5. Disselete an appliance and verify the default message(The variable name is 'text def_select_app_msg' in UIElements) is displayed.
    *6. You can overload 'additional_test' method to add more testing steps.
    
    Note: The variable names of default element in UIElements.conf need to add 'def_' key word.
    author: wchen
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        #Define 'self.exp_btn_status' to set the expected status of buttons, True for 'enabled', False for 'disabled'.
        #e.g.: self.exp_btn_status = {'button1':False,'button2':True,'button3':True}
        self.exp_btn_status = {}
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = list(self.report.be.dict_filter(self.report.el, ['table ']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
            
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.help_section = None
        self.help_link = False
        assert_true(Login().login())
        self.tree = DynaTree()
        self.el_section = None
        self.menu = Menu()
        self.init()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def reportDefaultViewTemp(self):
        self.before()
        #Verify page title
        if 'icon title' in self.report.el:
            self.step.genStep("Verify the title is '%s'." % self.report.el['text title'])
            assert_equal(self.report.be.icon(attr=self.report.el['icon title'],comment='Title', ignore_hidden=True).text,self.report.el['text title'])
        
        #Verify the help link.
        if self.help_link:
            common_el = self.report.be.el['common_element']
            self.step.genStep("Verify the help link(%s) and help content are displayed." % common_el['text help'])
            self.step.genInfo("Verify the help link(%s) is displayed." % common_el['text help'])
            assert_true(self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text title']).is_displayed())
            
            self.step.genInfo("Click the help link, and check the help content is displayed.")
            self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text title']).click()
            assert_true(self.report.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.report.el['text title']).is_displayed())
            
            self.step.genInfo("Click the help link, and check the help content is disappeared.")
            self.report.be.text(ui_name=common_el['text help'],comment='Help link', section=self.help_section if self.help_section else self.report.el['text title']).click()
            assert_false(self.report.be.icon(attr=common_el['icon help_content'],comment='Help content', section=self.help_section if self.help_section else self.report.el['text title']).is_displayed())
        
        #Verify status of page elements
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el,'def_').items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
            if val in self.exp_btn_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(self.report.be.button(ui_name=val, section=self.el_section).is_enabled() == self.exp_btn_status[val])
        
        #Verify "Refresh from appliance" link if it is existed.
        if 'button def_select_an_action' in self.report.el:
            self.step.genInfo("Verify the link '%s' is not displayed by default." % self.report.el['link refresh_from_app'])
            assert_false(self.report.be.link(ui_name=self.report.el['link refresh_from_app']).is_displayed())
            self.step.genInfo("Verify the link '%s' is displayed after clicking the '%s' button." % (self.report.el['link refresh_from_app'],self.report.el['button def_select_an_action']))
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
            assert_true(self.report.be.link(ui_name=self.report.el['link refresh_from_app']).is_displayed())
        
        if 'inputbox search' in self.report.el:
            self.step.genStep("Verify the element '%s' is displayed." % self.report.el['inputbox search'])
            assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox search']).is_displayed())
            
        if self.report.be.dict_filter(self.report.el,'table '):
            self.verifyTable()
        self.after()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
