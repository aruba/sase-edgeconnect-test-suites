from api.common.gms_dependency import *

class GmsTableAddEditDelTemp(object):
    """
    Steps of this template:
    1. Add a new entry in the table and save.
    2. Verify settings can be saved in WebUI.
    3. Verify the UI data is consistent with Rest API.
    4. Edit the entry and save.
    5. Verify settings can be saved in WebUI.
    6. Verify the UI data is consistent with Rest API.
    7. Delete the entry and save.
    8. Verify settings can be saved in WebUI.
    9. Verify the UI data is consistent with Rest API.
    
    author: wchen
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        self.add_entry_button = None
        self.save_button = None
        #The index column must be in the 'self.entry_val_orig'
        #e.g: self.entry_val_orig = [{'row1_col1':'val1','row1_col2':'val2'},{'row2_col1':'val1','row2_col2':'val2'}]
        self.entry_val_orig = []
        self.entry_val_edit = []
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def restore(self):
        #Hook the 'restore' method for restoring custom settings in tearDown.
        pass
    
    def close_dialog(self):
        pass
        
    def saveSettings(self):
        self.step.genStep('Save settings and refresh page.')
        self.page.be.button(ui_name=self.save_button).click(1)
        self.page.waitWaitingDialogInvisiable(10)
        assert_true(self.page.be.text(ui_name=self.page.el['text successful_msg']).is_displayed())
        self.refresh_page()
        
    def refresh_page(self):
        Sel().refresh()
        time.sleep(2)
        
    def __saveVerify(self,test_data=None):
        self.saveSettings()
        self.step.genStep('Verify settings can be saved in WebUI.')
        if test_data:
            cols = list(test_data[0].keys())
            act_ui_data = self.table.data(columns=cols)
            exp_data = []
            for row in test_data:
                exp_data.append([row[col] for col in cols])
            
            self.step.genInfo("The table data: %s" % act_ui_data)
            for data in exp_data:
                self.step.genInfo("Verify the expected entry(%s) is in the table." % data)
                assert_true(data in act_ui_data)
        else:
            act_ui_data = self.table.data(columns=self.table.index)
            self.step.genInfo('exp data: %s, act data: %s.' % (self.orig_entry, act_ui_data))
            assert_equal(sorted(self.orig_entry),sorted(act_ui_data))

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        #self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.init()
        self.menu = Menu()
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        TabNav().switch(self.page.menu_nav[1])
        self.table = self.page.tb
        
    def gmsTableAddEditDelTemp(self):
        self.before()
        self.orig_entry = self.table.data(columns=self.table.index)
        #Add entry
        self.step.genStep('Add new entries in the table and save settings.')
        for val in self.entry_val_orig:
            self.page.be.button(ui_name=self.add_entry_button).click()
            self.table.set(value=val)
        self.__saveVerify(self.entry_val_orig)
        
        #Edit entry
        self.step.genStep('Edit the entry in the table and save settings.')
        for i,val in enumerate(self.entry_val_edit):
            self.table.set(row=self.entry_val_orig[i][self.table.index],value=val)
            if self.table.index not in val:
                self.entry_val_edit[i][self.table.index] = self.entry_val_orig[i][self.table.index]
        self.__saveVerify(self.entry_val_edit)
        
        #Delete entry
        self.step.genStep('Delect the entries in the table and save settings.')
        for row in self.entry_val_edit:
            self.table.delete(row=row[self.table.index])
        self.__saveVerify()
        
        self.after()
        
    def tearDown(self):
        try:
            self.restore()
            test_entry = [x for x in self.table.data(columns=self.table.index) if x not in self.orig_entry]
            if test_entry:
                self.table.delete(row=list(map(list,list(zip(*test_entry))))[0])
            if self.page.be.button(ui_name=self.save_button).is_enabled():
                self.page.be.button(ui_name=self.save_button).click(1)
                self.page.waitWaitingDialogInvisiable(10)
            self.close_dialog()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
