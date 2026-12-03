from api.common.apmgm_dependency import *

class VxoaIcwResetTemp(object):
    '''
    Steps of this template:
    1. Save the value before changing 
    2. Change the value
    3. Click the 'Reset' button
    4. Verify the restored value is consistent to that of step 1
    
    *5. You can overload 'before' and 'after' method to add more testing steps.
    author: tjiaen
    '''

    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        #Define 'self.be_conf' to set the BasicElementOperation instance and value
        self.be_conf = {}
        #Define 'self.be_conf' to set table data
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
                   
    def __getBeData(self):
        be_data = {}
        for element in list(self.be_conf.keys()):
            be_data[element] = eval(element).value
        return be_data
        
    def __getTbData(self):
        tb_data = []
        if self.tb_set:
            tb_data = self.page.tb.data()
        return tb_data
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.be_conf = {}
        self.tb_set = []
        self.init()

    def vxoaIcwResetTemp(self, wait=3):
        self.before()
        
        self.step.genStep('Save the original data')
        self.be_orig = self.__getBeData()
        self.tb_orig = self.__getTbData()
        
        self.step.genStep('Change the setting')
        self.config()
        
        assert_false('Disabled' in self.page.be.link(ui_name=self.page.el['link def_reset'], ignore_hidden=True).attr_class)
        self.step.genStep('Click the "Reset" button')        
        #click the 'Reset' link to reset data
        self.page.be.link(ui_name=self.page.el['link def_reset']).click(wait)
        self.page.waitWaitingDialogInvisiable(30)
        assert_true('Disabled' in self.page.be.link(ui_name=self.page.el['link def_reset'], ignore_hidden=True).attr_class)
        
        self.step.genStep('Verify the data')
        #compare the data with the original ones to see if they are consistent
        self.be_cur = self.__getBeData()
        assert_equal(self.be_orig, self.be_cur)
        self.tb_cur = self.__getTbData()
        assert_equal(self.tb_orig, self.tb_cur)
        
        self.after()
    
    def tearDown(self):
        try:
            self.page.closeCfgWizard()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
