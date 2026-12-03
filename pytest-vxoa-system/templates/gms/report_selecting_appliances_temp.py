from api.common.gms_dependency import *

class ReportSelAppliancesTemp(object):
    """
    Steps of this template:
    1. Do some settings in template group if the testing need.
    2. Select an appliance in the tree.
    3. Verify that only the entry of selected appliances is in the table.
    4. Select another appliance in the tree.
    5. Verify that only the entries of selected appliances are in the table.
    6. Deselect one of appliances in the tree.
    7. Verify that the entries of that appliance is not in the table.
    8. Deselect the last appliance in the tree.
    9. Verify that the default message(variable name:'text def_select_app_msg') is displayed.
    10. Restore settings in template group if the testing need.
    author: wchen
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def config(self):
        #Hook the 'config' method for adding configuration for template.
        pass
    
    def restore(self):
        #Hook the 'restore' method for adding additional restore settings.
        self.tg.switchTempGroup(self.tg.el['default_temp_group'])
        self.tg.deselectAllTemplates()
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.init()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.tree = DynaTree()
        
    def reportSelAppliancesTemp(self,config_req=False):
        self.before()
        self.config_req = config_req
        if self.config_req:
            self.tg = TemplateGroups()
            self.step.genStep("Click '%s' link." % self.report.el['text def_link_template'])
            self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
            
            self.groupname = genRandomChar('alphabet', 8)
            self.step.genStep("Create a new template group %s" % self.groupname)
            self.tg.saveAsTempGroup(self.groupname)
            
            self.step.genStep("Configure a template")
            self.config()
            
            self.step.genStep("Apply the template to all appliances")
            self.tree = DynaTree()
            self.tree.select(self.tree.el['link tree_root'])
            self.active_temp = self.tg.activeTemplate()
            self.tg.applyTemp(self.active_temp)
            self.tree.disselect(self.tree.el['link tree_root'])
            TabNav().switch(self.report.menu_nav[1])
            
        selected_apps = []
        apps = self.tree.getAppIPName()
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Select a appliance(%s) in the tree." % app)
            self.tree.select(app)
            time.sleep(10)
            selected_apps.append([app_name])
            self.report.waitProgressBarInvisiable()
            tb_content = self.report.tb.data(columns=[self.report.el['table appliance_name']])
            self.step.genInfo('Table Content: %s. Expected value: %s' % (tb_content,selected_apps))
            assert_true(assertRecordsEqual(tb_content,selected_apps))
        
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Deselect a appliance(%s) in the tree." % app)
            self.tree.disselect(app)
            time.sleep(10)
            selected_apps.remove([app_name])
            self.report.waitProgressBarInvisiable()
            tb_content = self.report.tb.data(columns=[self.report.el['table appliance_name']])
            if selected_apps:
                self.step.genInfo('Table Content: %s. Expected value: %s' % (tb_content,selected_apps))
                assert_true(assertRecordsEqual(tb_content,selected_apps))
            else:
                exp_apps = [[x[1]] for x in apps]
                self.step.genInfo('Table Content: %s. Expected value: %s' % (tb_content,exp_apps))
                assert_true(assertRecordsEqual(tb_content,exp_apps))
                
        self.after()
    def tearDown(self):
        try:
            if self.config_req:
                self.step.genStep("Restore the settings.")
                self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
                self.tree.select(self.tree.el['link tree_root'])
                self.restore()
                self.tg.applyTemp(self.active_temp)
                self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
