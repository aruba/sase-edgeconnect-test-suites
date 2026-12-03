from api.common.gms_dependency import *

class ReportSearchTemp(object):
    """
    Steps of this template:
    1. Select all appliances in the tree.
    2. Fill each appliance IP into 'Search' inputbox.
    3. Verify the entry which include the key word is displayed in the table.
    4. Clear the 'Search' inputbox
    5. Verify all entry is displayed in the table.
    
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
        self.search_column = None
        self.search_area = None
        self.template_name = None
        self.tg = TemplateGroups()
        self.init()
        if self.search_column == None: self.search_column = self.report.el['table appliance_name']
        if not self.template_name: self.template_name = self.report.menu_nav[1]
        tree = DynaTree()
        tree.select(self.report.be.el['gms_tree']['link tree_root'])
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        #self.report.waitProgressBarInvisiable()
        
    def reportSearchTemp(self,config_req=False):
        self.before()
        self.config_req = config_req
        if self.config_req:
            self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
            self.groupname = genRandomChar('alphabet', 8)
            self.step.genStep("Create a new template group %s" % self.groupname)
            self.tg.addTempGroup(self.groupname)
            
            self.step.genStep("Switch to template %s" % self.template_name)
            self.tg.switchTemplate(self.template_name)
            
            self.step.genStep("Configure a template")
            self.config()
            
            self.step.genStep("Apply the template to all appliances")
            self.tg.applyTemp(self.template_name)
            self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
            
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
            self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
            self.report.waitProgressBarInvisiable()
        org_ent = self.report.tb.data()
        
        search_keys = list(set(map(list,list(zip(*self.report.tb.data(self.search_column))))[0]))
        search_keys.append(genRandomChar('alphabet', 12))
        search_keys.append('\ue007')
        for key in search_keys:
            self.step.genStep('Input key "%s" in "%s" field.' % (key, self.report.el['inputbox search']))
            self.report.be.inputbox(ui_name=self.report.el['inputbox search'],section =self.search_area).set(key)
            self.step.genStep('Verify entries containing this key will be displayed.')
            exp_ent = org_ent if key == '\ue007' else [x for x in org_ent if any(isinstance(y, str) and key in y for y in x)]
            cur_ent = self.report.tb.data()
            self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_ent, exp_ent))
            assert_true(assertRecordsEqual(cur_ent, exp_ent))
        self.after()
        
    def tearDown(self):
        try:
            if self.config_req:
                self.step.genStep("Restore the settings.")
                self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
                time.sleep(5)
                self.restore()
                self.tg.applyTemp(self.template_name)
                self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
