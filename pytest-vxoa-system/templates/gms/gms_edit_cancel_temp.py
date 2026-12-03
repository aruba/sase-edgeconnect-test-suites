from api.common.gms_dependency import *

class GmsEditCancelTemp(object):
    """
    Steps of this template:
    1. Click on Edit link in report.
    2. Verify edit dialog is opened.
    3. Verify buttons Apply and Cancel are disabled.
    4. Configure settings in Edit dialog.
    5. Verify buttons Apply and Cancel are enabled.
    6. Click on button Cancel.
    7. Verify dialog is not closed.
    8. Verify settings are restored
    9. Verify buttons Apply and Cancel are disabled.
    10. Close the Edit dialog.
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        self.report.vel = None
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def extra(self):
        #Hook the 'extra' method for adding extra operations.
        pass
    
    def config(self):
        #Hook the 'config' method for configuring settings in Edit dialog.
        pass
    
    def getSettings(self):
        #Hook the 'getSettings' method for getting settings in Edit dialog.
        pass
    
    def restore(self):
        #Hook the 'restore' method for adding additional operations after testing.
        pass
    
    def verifyApplyCancelButtons(self, enabled=True):
        button_set = self.report.be.icon(attr=self.common_el['icon btn_set'], section=self.edit_section).xpath
        self.step.genStep("Verify buttons Apply and Cancel are %s." % ("enabled" if enabled else "disabled"))
        self.apply_btn = self.report.be.button(ui_name=self.common_el['button apply'], section=button_set)
        self.cancel_btn = self.report.be.button(ui_name=self.common_el['button cancel'], section=button_set)
        assert_true(self.apply_btn.is_enabled() == enabled and self.cancel_btn.is_enabled() == enabled)
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.app = ApMgmGlobals.getAppliance()
        self.tree = DynaTree()
        self.ip_name = self.tree.getAppIPName()[0]
        self.app_name = self.app['name'].upper()
        self.menu = Menu()
        self.init()
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def gmsEditCancelTemp(self):
        self.before()
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app_name))
        self.step.genStep("Click Edit icon.")
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.extra()
        self.step.genStep("Verify the Edit dialog is displayed.")
        assert_true(self.edit_sec.is_displayed())
        self.verifyApplyCancelButtons(False)
        
        self.step.genStep("Configure settings in Edit dialog.")
        self.step.genInfo("Get original settings.")
        self.orig_settings = self.getSettings()
        self.config()
        self.verifyApplyCancelButtons(True)
        
        self.step.genStep("Verify settings are changed.")
        self.step.genInfo("Get changed settings.")
        self.changed_settings = self.getSettings()
        self.step.genInfo("Orig: %s, changed: %s." % (self.orig_settings, self.changed_settings))
        assert_true(self.orig_settings != self.changed_settings)
        
        self.step.genStep("Click on button Cancel.")
        self.cancel_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify Edit dialog is not closed.")
        assert_true(self.edit_sec.is_displayed())
        self.verifyApplyCancelButtons(False)
        
        self.step.genStep("Verify settings are restored.")
        self.step.genInfo("Get restored settings.")
        self.restored_settings = self.getSettings()
        self.step.genInfo("Orig: %s, restored: %s." % (self.orig_settings, self.restored_settings))
        assert_true(self.orig_settings == self.restored_settings)
        
        self.after()
        
        self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
        
    def tearDown(self):
        try:
            self.restore()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
