from api.common.gms_dependency import *

class GmsEditDefaultViewTemp(object):
    """
    Steps of this template:
    1. Verify the edit dialog is displayed.
    2. Verify the dialog title.
    3. Verify the page title.
    4. Verify the default elements are displayed.
    5. Verify the help content can be expanded and collapsed.
    6. Verify the edit dialog can be close.
    author: rwei
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        self.report.vel = None
        self.exp_btn_status = {}
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def extra(self):
        #Hook the 'extra' method for adding extra operations.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def restore(self):
        #Hook the 'restore' method for adding additional operations after testing.
        pass
    
    def verifyApplyCancelButtons(self):
        button_set = self.report.be.icon(attr=self.common_el['icon btn_set'], section=self.edit_section).xpath
        self.step.genInfo("Verify '%s' is displayed." % self.common_el['button apply'])
        assert_true(self.report.be.button(ui_name=self.common_el['button apply'], section=button_set).is_displayed())
        self.step.genInfo("Verify '%s' is disabled." % self.common_el['button apply'])
        assert_false(self.report.be.button(ui_name=self.common_el['button apply'], section=button_set).is_enabled())
        self.step.genInfo("Verify '%s' is displayed." % self.common_el['button cancel'])
        assert_true(self.report.be.button(ui_name=self.common_el['button cancel'], section=button_set).is_displayed())
        self.step.genInfo("Verify '%s' is disabled." % self.common_el['button cancel'])
        assert_false(self.report.be.button(ui_name=self.common_el['button cancel'], section=button_set).is_enabled())
    
    def verifyDefaultElements(self):
        for key,val in list(self.report.be.dict_filter(self.report.vel,self.def_keys).items()):
            if val in [self.common_el['button apply'],self.common_el['button cancel']]: continue
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.edit_section).is_displayed())
            if val in self.exp_btn_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(self.report.be.button(ui_name=val, section=self.edit_section).is_enabled() == self.exp_btn_status[val])
    
    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, self.def_header_keys).values())
        self.report.vtb = self.report.tb(table=self.edit_section)
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.app = ApMgmGlobals.getAppliance()
        self.tree = DynaTree()
        self.ip_name = self.tree.getAppIPName()[0]
        self.app_name = self.app['name'].upper()
        self.menu = Menu()
        self.def_keys = [' def_']
        self.def_header_keys = ['table ']
        self.dialog_title = None
        self.title = None
        self.help_link = True
        self.exp_btn_status = {}
        self.init()
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def gmsEditDefaultViewTemp(self):
        self.before()
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app_name))
        self.step.genStep("Click Edit icon.")
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.extra()
        self.step.genStep("Verify the edit dialog is displayed.")
        assert_true(self.edit_sec.is_displayed())
        
        self.step.genStep("Verify the dialog title.")
        self.dialog_title = self.dialog_title if self.dialog_title else "%s - %s" % (self.report.menu_nav[1], self.app_name)
        assert_true(self.report.be.text(ui_name=self.dialog_title, section=self.edit_section).is_displayed())
        
        self.step.genStep("Verify the page title.")
        assert_true(self.report.be.text(ui_name=self.title if self.title else self.report.vel['text title'], section=self.edit_section).is_displayed())
        
        self.step.genStep("Verify all elements are displayed.")
        self.verifyApplyCancelButtons()
        self.verifyDefaultElements()
        if self.report.be.dict_filter(self.report.vel,'table '):
            self.verifyTable()
            
        if self.help_link:
            self.step.genStep("Verify help content can be expanded.")
            self.report.be.text(ui_name=self.common_el['text help'],comment='Help link', section=self.edit_section).click()
            assert_true(self.report.be.icon(attr=self.common_el['icon help_content'],comment='Help content', section=self.edit_section).is_displayed())
            self.step.genStep("Verify help content can be collapsed.")
            self.report.be.text(ui_name=self.common_el['text help'],comment='Help link', section=self.edit_section).click()
            assert_false(self.report.be.icon(attr=self.common_el['icon help_content'],comment='Help content', section=self.edit_section).is_displayed())
        
        self.after()
        
        self.step.genStep("Verify edit dialog can be closed.")
        self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
        assert_false(self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False).is_displayed())
        
    def tearDown(self):
        try:
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
