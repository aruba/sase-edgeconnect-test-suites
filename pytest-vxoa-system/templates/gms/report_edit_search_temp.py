from api.common.gms_dependency import *

class ReportEditSearchTemp(object):
    """
    Steps of this template:
    1. Click edit for one of appliance
    2. Make sure there are data in table
    3. Fill related data into 'Search' inputbox.
    4. Verify the entry which include the key word is displayed in the table.
    5. Clear the 'Search' inputbox
    6. Verify all entry is displayed in the table.
    7. Restore back
    author: zzhou
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        self.report.vel = None

    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        #use cli or restapi, or configuration in appliance page to make inforamtion if there is nothing in table
        pass
        
    def config(self):
        #basic config the table after click "edit"
        pass
        
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def restore(self):
        #restore back
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.search_column = None
        self.init()
        if self.search_column == None: self.search_column = self.report.el['table priority']
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.tree.select(self.appliance_1)
        self.common_el = self.report.be.el['common_element']
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        #self.report.waitProgressBarInvisiable()
        
    def reportEditSearchTemp(self):
        self.before()
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.config()

        org_ent = self.report.vtb.data()
        search_keys =self.report.vtb.data(self.search_column)[0]
        search_keys.append(genRandomChar('alphabet', 12))
        search_keys.append('\ue007')
        self.step.genStep("get data:%s" % search_keys)
        for key in search_keys:
            self.step.genStep('Input key "%s" in "%s" field.' % (key, self.report.vel['inputbox def_search']))
            self.report.be.inputbox(ui_name=self.report.vel['inputbox def_search'],ignore_hidden=True,section =self.edit_section).set(key)
            self.step.genStep('Verify entries containing this key will be displayed.')
            exp_ent = org_ent if key == '\ue007' else [x for x in org_ent if any(isinstance(y, str) and key in y for y in x)]
            cur_ent = self.report.vtb.data()
            self.step.genInfo('Cur data: %s, exp data: %s.' % (cur_ent, exp_ent))
            assert_true(assertRecordsEqual(cur_ent, exp_ent))            
        self.after()
        
    def tearDown(self):
        try:
            self.restore()
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
    
