from api.common.gms_dependency import *

class TGSaveCancelTemp(object):
    """
    Steps of this template:
    1. Open templates tab, select default template group and select a template.
    2. Deselect all checkboxes and save, verify the buttons.
    3. Select the template checkbox, verify the buttons.
    4. Click cancel button, verify the buttons.
    5. Select the template checkbox, click save button, verify the buttons.
    6. Make some changes for the template, verify the buttons.
    7. Click cancel button, verify the buttons.
    8. Make some changes for the template, and 'Save as' to a new template group, verify the buttons.
    9. Make some changes for the template, verify the buttons.
    7. Click cancel button, verify the buttons.
    8. Make some changes for the template, and click save button, verify the buttons.
    
    author: rwei
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.temp = None
        self.tgel = None
        
    def configDef(self):
        #Hook the 'configDef' method.
        pass
    
    def configUsr(self):
        #Hook the 'configUsr' method.
        pass
        
    def verifyCancel(self):
        #Hook the 'verifyCancel' method.
        pass
        
    def verifySaveAs(self):
        #Hook the 'verifySaveAs' method.
        pass
    
    def verifySave(self):
        #Hook the 'verifySave' method.
        pass
    
    def verifyStatus(self, status):
        assert_equal(self.save_btn.is_enabled(), status[0])
        assert_equal(self.saveas_btn.is_enabled(), status[1])
        assert_equal(self.cancel_btn.is_enabled(), status[2])
        assert_equal(self.apply_btn.is_enabled(), status[3])
        assert_equal(self.temp in self.tg.getTempList(), status[4])
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def save(self):
        self.save_btn.click(3)
        self.tg.waitWaitingDialogInvisiable()
        time.sleep(5)
        
    def saveas(self):
        self.saveas_btn.click(1)
        self.tg.be.inputbox(ui_name=self.tg.el['inputbox tg_name']).set(genRandomChar("alphabet", 8))
        self.tg.be.button(ui_name=self.tg.el['button save'], section=self.tg.el['section createtg']).click(3)
        self.tg.waitWaitingDialogInvisiable()
        time.sleep(5)
    
    def cancel(self):
        self.cancel_btn.click(5)
        
    def clickNatAdvIcon(self):
        #Click Advanced Icon in NAT template in the main process, if the template is not nat, just pass.
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.init()
        self.menu = Menu()
        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.step.genStep("Clean up templates and select default template group")
        self.tg.delTempGroup()
        self.tg.deselectAllTemplates()
        self.panel = self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath
        self.save_btn = self.tg.be.button(ui_name=self.tg.el['button save'], section=self.panel)
        self.saveas_btn = self.tg.be.button(ui_name=self.tg.el['button saveas'], section=self.panel)
        self.cancel_btn = self.tg.be.button(ui_name=self.tg.el['button cancel'], section=self.panel)
        self.apply_btn = self.tg.be.button(ui_name=self.tg.el['button apply_templates'], section=self.panel)
        self.save_btn.click(1)
        self.tg.waitWaitingDialogInvisiable()
        
    def tgSaveCancelTemp(self):
        self.before()
        self.step.genStep("Verify buttons status before selecting the template")
        self.verifyStatus([False, True, False, False, False])
        self.step.genStep("Select the template")
        self.tg.selectTemplates(self.temp)
        self.clickNatAdvIcon()
        self.step.genStep("Verify buttons status after selecting the template")
        self.verifyStatus([True, True, True, False, True])
        self.step.genStep("Click 'Cancel' button and Verify buttons status")
        self.cancel_btn.click(5)
        self.verifyStatus([False, True, False, False, False])
        self.step.genStep("Select the template and click 'Save' button")
        self.tg.selectTemplates(self.temp)
        self.save()
        self.verifyStatus([False, True, False, True, True])
        self.step.genStep("Make some changes for the default template")
        self.configDef()
        self.verifyStatus([True, True, True, False, True])
        self.step.genStep("Click cancel button, verify the buttons.")
        self.cancel()
        self.verifyStatus([False, True, False, True, True])
        self.verifyCancel()
        self.step.genStep("Make some changes for the default template,  and 'Save as' to a new template group.")
        self.configDef()
        self.saveas()
        time.sleep(2)
        self.verifyStatus([False, True, False, True, True])
        self.verifySaveAs()
        self.step.genStep("Make some changes for the user-defined template")
        self.configUsr()
        self.verifyStatus([True, True, True, False, True])
        self.step.genStep("Click cancel button, verify the buttons.")
        self.cancel()
        self.verifyStatus([False, True, False, True, True])
        self.verifySaveAs()
        self.step.genStep("Make some changes for the user-defined template, and click save button.")
        self.configUsr()
        self.save()
        self.verifyStatus([False, True, False, True, True])
        self.verifySave()
        
        self.after()
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
