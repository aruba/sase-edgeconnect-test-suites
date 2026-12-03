from api.common.gms_dependency import *

class TGApplySettingTemp(object):
    """
    Steps of this template:
    1. Open templates tab and apply a specific template with IPv6 data to all appliances.
    3. Verify the Template UI data is consistent with Rest API.
    3. Switch to report tab and click on "Refresh from appliance" button.
    4. Verify the UI report data is consistent with Rest API.
    
    author: wchen
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        
    def config(self):
        #Hook the 'config' method for generating settings to configure tempalte.
        pass
    
    def getTempUI(self):
        #Hook the 'getTempUI' method for getting data from Template UI.
        self.temp_ui = self.tg.tb.data(columns='', included=False)
        
    def getTempRest(self):
        #Hook the 'getTempRest' method for getting data from Template UI.
        self.tg_rst1 = self.tg.parseRouteRest(self.rest1)
        self.tg_rst2 = self.tg.parseRouteRest(self.rest2)
        
    def getUIReport(self):
        #Hook the 'getUIReport' method for getting data from UI report.
        self.ui_rep = self.report.tb.data(columns=list(self.report.be.dict_filter(self.report.el,'table edit').values()), included=False)
        
    def getReportRest(self):
        #Hook the 'getRest' method for getting data from Rest API.
        rest_config = [[self.app1['name'].upper(),self.rest1],[self.app2['name'].upper(),self.rest2]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def restore(self):
        #Hook the 'restore' method for adding additional restore settings.
        self.tg.switchTempGroup(self.tg.el['default_temp_group'])
        self.tg.deselectAllTemplates()

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tg = TemplateGroups()
        self.init()
        self.menu = Menu()
        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        
    def tgApplySettingTemp(self):
        self.before()
        #Open templates tab and apply a specific template to all appliances.
        self.groupname = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group %s" % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.step.genStep("Switch to template %s" % self.template_name)
        self.tg.switchTemplate(self.template_name)
        self.tree.select(self.tree.el['link tree_root'])
        self.config()
        self.tg.applyTemp(self.tg.activeTemplate())
        
        #Verify the template UI data is consistent with Rest API.
        self.step.genStep('Verify the template UI data is consistent with Rest API.')
        self.rest1 = applianceGet(self.report.rest, other_app='no')
        self.rest2 = applianceGet(self.report.rest, other_app='yes')
        self.getTempUI()
        self.getTempRest()
        self.step.genInfo('GMS UI report data: %s, Rest data of Appliance A: %s. Rest data of Appliance B: %s.' % (self.temp_ui, self.tg_rst1, self.tg_rst2))
        assert_true(assertRecordsEqual(self.temp_ui, self.tg_rst1))
        assert_true(assertRecordsEqual(self.temp_ui, self.tg_rst2))
        
        #Switch to report tab and click on "Refresh from appliance" button.
        self.step.genStep('Switch to report tab.')
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep('Click on "Refresh from appliance" button.')
        self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
        self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        self.report.waitProgressBarInvisiable()
        #assert_true(self.report.be.text(ui_name=self.report.el['text def_refresh_msg']).is_displayed())
        
        #Verify the UI report data is consistent with Rest API.
        self.step.genStep('Verify the UI report data is consistent with Rest API.')
        self.getUIReport()
        self.getReportRest()
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))
        
        self.after()
        
    def tearDown(self):
        try:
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
