from api.common.apmgm_dependency import *

class VxoaIcwUnsavedChangesTemp(object):
    """
    Steps of this template:
    1. Configure settings.
    2. Link 'Reset Step' becomes enabled.
    3. Click 'Prev' link
    4. Verify confirm dialog appears.
    5. Click 'Back to Step' button.
    6. Verify the current step is not changed, the table data is the configured data.
    7. Click 'Prev' link and then click 'Discard Changes' button.
    8. Verify the current step is previous step.
    9. Click 'Next' link.
    10. Verify the current step is current step, and the table data is the original data.
    11. Change settings again, click 'Prev' link and click 'Apply Changes' button.
    12. Verify the current step is previous step.
    13. Click 'Next' link.
    14. Verify the current step is current step, and the table data is the configured data.
    
    *15. You can overload 'before' and 'after' method to add more testing steps.
    
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        #Define 'self.be_conf' to set the BasicElementOperation instance with value
        #e.g.self.be_conf = {"self.page.be.checkbox(ui_name='Select')":True, "self.page.be.inputbox(ui_name='Name')":'John'}
        self.be_conf = {}
        #Define 'self.be_conf' to set table data
        #e.g.self.tb_set = [{'row1_col1':'val1','row1_col2':'val2'},{'row2_col1':'val1','row2_col2':'val2'}]
        self.tb_set = []
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def config(self):
        for element,val in list(self.be_conf.items()):
            eval(element).set(val)
        for i,val in enumerate(self.tb_set):
            self.page.tb.set(row=i+1, value=val)
        self.tb_conf = self.getTbData()
            
    def verifyBackToStep(self):
        self.verifyData([self.be_conf, self.tb_conf])
    
    def verifyDiscardChanges(self):
        self.verifyData([self.be_orig, self.tb_orig])
    
    def verifyApplyChanges(self):
        self.verifyData([self.be_conf, self.tb_conf])
    
    def restore(self):
        if self.cur_step != self.page.curStep():
            self.page.be.text(ui_name=self.cur_step, section=self.page.be.icon(attr=self.page.el['icon nav_menu']).xpath).click(8)
            self.page.waitWaitingDialogInvisiable()
        for element,val in list(self.be_orig.items()):
            eval(element).set(val)
        for i,data in enumerate(self.tb_orig):
            self.page.tb.set(row=i+1, value=data)
        self.page.be.icon(attr=self.page.el['icon btn_next'], ignore_hidden=True).click(8)
        self.page.waitWaitingDialogInvisiable()
    
    def verifyData(self, data):
        be_cur = self.getBeData()
        self.step.genInfo('Exp be value: %s, cur be value: %s.' % (data[0], be_cur))
        assert_equal(data[0], be_cur)
        tb_cur = self.getTbData()
        self.step.genInfo('Exp tb value: %s, cur tb value: %s.' % (data[1], tb_cur))
        assert_true(assertRecordsEqual(data[1], tb_cur))
    
    def getBeData(self):
        be_data = {}
        for element in list(self.be_conf.keys()):
            be_data[element] = eval(element).value
        return be_data
    
    def getTbData(self):
        tb_data = []
        if self.tb_set:
            tb_data = self.page.tb.data()
        return tb_data
    
    def extraConfirm(self):
        pass
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.be_conf = {}
        self.tb_conf = []
        self.tb_set = []
        self.init()
        
    def vxoaIcwUnsavedChangesTemp(self):
        self.before()
        
        steps = self.page.be.icon(attr=self.page.el['icon nav_menu']).text.split('\n')
        cur_step = self.cur_step = self.page.curStep()
        pre_step = steps[steps.index(cur_step)-1]
        self.be_orig = self.getBeData()
        self.tb_orig = self.getTbData()
        
        #Configure settings
        self.step.genStep('Change settings.')
        self.config()
        
        self.step.genStep('Link "%s" becomes enabled.' % self.page.el['link def_reset'])
        assert_true('Disabled' not in self.page.be.link(ui_name=self.page.el['link def_reset'], ignore_hidden=True).attr_class)
        
        #Verify confirm dialog is shown when there are unsaved changes
        self.step.genStep('Click "%s" link.' % self.page.el['link def_pre'])
        self.page.be.link(ui_name=self.page.el['link def_pre'], ignore_hidden=True).click()
        
        self.step.genStep('Verify confirm dialog is displayed.')
        assert_equal(self.page.be.icon(attr=self.page.be.el['common_element']['icon dialog_content'], ignore_hidden=True).text, self.page.el['text unsaved_changes'])
        for btn in list(self.page.be.dict_filter(self.page.el, ['button confirm_']).values()):
            assert_true(self.page.be.button(ui_name=btn).is_displayed())
        
        #Verify "Back to step" button works correctly
        self.step.genStep('Click "%s" button.' % self.page.el['button confirm_back'])
        self.page.be.button(ui_name=self.page.el['button confirm_back']).click()
        
        self.step.genStep('Verify the current step is not changed. the data is the configured data.')
        assert_equal(cur_step, self.page.curStep())
        self.verifyBackToStep()
        
        #Verify "Discard Changes" button works correctly
        self.step.genStep('Click %s link and then click "%s" button.' % (self.page.el['link def_pre'], self.page.el['button confirm_discard']))
        self.page.be.link(ui_name=self.page.el['link def_pre'], ignore_hidden=True).click()
        self.page.be.button(ui_name=self.page.el['button confirm_discard']).click(8)
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the current step is "%s".' % pre_step)
        assert_equal(pre_step, self.page.curStep())
        
        self.step.genStep('Click "Next" link.')
        self.page.be.icon(attr=self.page.el['icon btn_next'], ignore_hidden=True).click(8)
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the current step is "%s", and the table data is the original data.' % cur_step)
        assert_equal(cur_step, self.page.curStep())
        self.verifyDiscardChanges()
        
        #Verify "Apply Changes" button works correctly
        self.step.genStep('Change settings again, click "%s" link and click "%s" button.' % (self.page.el['link def_pre'], self.page.el['button confirm_apply']))
        self.config()
        self.page.be.link(ui_name=self.page.el['link def_pre'], ignore_hidden=True).click()
        self.page.be.button(ui_name=self.page.el['button confirm_apply']).click(8)
        self.extraConfirm()
        self.page.waitWaitingDialogInvisiable()
        time.sleep(3)
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the current step is "%s".' % pre_step)
        assert_equal(pre_step, self.page.curStep())
        
        self.step.genStep('Click "Next" link.')
        self.page.be.icon(attr=self.page.el['icon btn_next'], ignore_hidden=True).click(8)
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the current step is "%s", and the table data is the configured data.' % cur_step)
        assert_equal(cur_step, self.page.curStep())
        self.verifyApplyChanges()
        
        self.after()
        
    def tearDown(self):
        try:
            self.restore()
            self.page.closeCfgWizard()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
