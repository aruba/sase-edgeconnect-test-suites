from api.common.gms_apmgm_dependency import *

class ReportDataTemp(object):
    """
    Steps of this template:
    1. Select an appliance in the tree from GMS
    2. Add a new entry from appliance, click Refresh button from GMS.
    3. Verify the table data is correct.
    4. Modify the new entry from appliance, click Refresh button from GMS.
    5. Verify the table data is correct.
    6. Delete the new entry from appliance, click Refresh button from GMS.
    7. Verify the table data is correct.
    author: rwei
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        self.vxoa = None
        
    def add(self):
        #Hook the 'add' method for adding new entry from appliance
        pass
        
    def modify(self):
        #Hook the 'modify' method for modifying entry from appliance
        pass
        
    def delete(self):
        #Hook the 'delete' method for deleting new entry from appliance
        pass
        
    def verify(self):
        self.step.genStep("Verify the table data is correct")
        rest1 = applianceGet(self.report.rest)
        rest_config = [[self.app1['name'].upper(),rest1]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.ui_rep = self.report.tb.data(columns=list(self.report.be.dict_filter(self.report.el,'table edit').values()), included=False)
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))
        
    def verifyDelete(self):
        self.verify()
        
    def restore(self):
        self.delete()
        
    def before(self):
        #Hook the 'before' method for add additional operations before testing.
        pass
        
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.sel = Sel()
        self.app1 = ApMgmGlobals.getAppliance()
        self.gms_window = self.sel.getCurrentWindow()
        self.vxoa_window = self.sel.openNewWindow()
        self.sel.switchWindow(self.vxoa_window)
        assert_true(LoginAp(self.app1).login())
        self.init()
        self.sel.switchWindow(self.gms_window)
        self.menu = MenuGms()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.tree = DynaTreeGms()
        self.tree.select("%s (%s)" % (self.app1['mgmt_addr'], self.app1['name'].upper()))
    
    def reportDataTemp(self):
        
        self.before()
        self.step.genStep("Add a new entry from appliance")
        self.sel.switchWindow(self.vxoa_window)
        self.add()
        self.step.genStep("Click Refresh button from GMS.")
        self.sel.switchWindow(self.gms_window)
        if 'button def_select_an_action' in self.report.el:
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
            self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        else:
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        self.verify()
        self.step.genStep("Modify the new entry from appliance")
        self.sel.switchWindow(self.vxoa_window)
        self.modify()
        self.step.genStep("Click Refresh button from GMS.")
        self.sel.switchWindow(self.gms_window)
        if 'button def_select_an_action' in self.report.el:
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
            self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        else:
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        self.verify()
        self.step.genStep("Delete the new entry from appliance")
        self.sel.switchWindow(self.vxoa_window)
        self.delete()
        self.step.genStep("Click Refresh button from GMS.")
        self.sel.switchWindow(self.gms_window)
        if 'button def_select_an_action' in self.report.el:
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
            self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        else:
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        
        self.verifyDelete()
        
        self.after()
        
    def tearDown(self):
        try:
            self.sel.switchWindow(self.vxoa_window)
            self.restore()
            LogoutAp().logout()
            self.sel.switchWindow(self.gms_window)
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
