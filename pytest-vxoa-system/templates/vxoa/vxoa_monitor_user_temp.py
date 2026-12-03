from api.common.apmgm_dependency import *

class VxoaMonitorUserTemp(object):
    """
    Steps of this template:
    1. Configure some settings in the page.
    2. Click Apply button.
    3. Message "The request cannot be completed: you do not have sufficient privileges." should be displayed.
    4. Refresh the page.
    5. Verify the settings are not saved.
    
    *6. You can overload 'before' and 'after' method to add more testing steps.
    
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        
        #Define 'self.basic_element' to set the specific values for element(s)
        #e.g.:self.basic_element = {"self.page.be.inputbox(ui_name='xxx')":'data', "self.page.be.checkbox(ui_name='xxx')":True}
        
        #Define 'self.table_data' to set the specific values for table(s)
        #e.g.:self.table_data = {self.page.tb:{'row':range(n), 'value':['test',None]}, self.page.tb2:{'row':'1', 'value':{'col1':'data1', 'col2':'data2'}}}
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def config(self):
        #Hook the 'config' method for configuring settings.
        self.step.genStep('Configure some settings in the page.')
        self.orig_vals = []
        for loc,val in list(self.basic_element.items()):
            self.orig_vals.append(eval(loc).value)
        for tb,args in list(self.table_data.items()):
            self.orig_vals.append(tb.data())
        for loc,val in list(self.basic_element.items()):
            eval(loc).set(val)
        for tb,args in list(self.table_data.items()):
            if not isinstance(args['row'], list):
                args['row'] = [args['row']]
            for row_index in args['row']:
                tb.set(row=row_index, value=args['value'])
    
    def verify(self):
        #Hook the 'verify' method for verifying the settings that applied are not saved.
        self.step.genStep('Verify the settings are not saved.')
        Sel().refresh()
        time.sleep(5)
        for loc,val in list(self.basic_element.items()):
            exp_val = self.orig_vals.pop(0)
            act_val = eval(loc).value
            self.step.genInfo('Exp_val: %s, act_val: %s.' % (exp_val, act_val))
            assert_equal(exp_val, act_val)
        for tb,args in list(self.table_data.items()):
            exp_val = self.orig_vals.pop(0)
            act_val = tb.data()
            self.step.genInfo('Exp_val: %s, act_val: %s.' % (exp_val, act_val))
            assert_true(assertRecordsEqual(exp_val, act_val))
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data['monitor_user'][0], self.drive_data['monitor_user'][1]))
        self.basic_element = {}
        self.table_data = {}
        self.apply_btn = None
        self.init()
        if self.apply_btn is None: self.apply_btn = self.page.el['button def_apply']
        
    def vxoaMonitorUserTemp(self):
        self.before()
        
        #Configure settings.
        self.config()
        
        #Click Apply button, verify forbidden message is displayed.
        self.step.genStep('Click %s button.' % self.apply_btn)
        self.page.be.button(ui_name=self.apply_btn).click()
        self.page.waitWaitingDialogInvisiable()
        self.step.genStep('Verify message "%s" is displayed.' % self.page.be.el['common_element']['text no_permission'])
        assert_true(self.page.be.text(ui_name=self.page.be.el['common_element']['text no_permission']).is_displayed())
        
        #Verify settings are not changed.
        self.verify()
        
        self.after()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
