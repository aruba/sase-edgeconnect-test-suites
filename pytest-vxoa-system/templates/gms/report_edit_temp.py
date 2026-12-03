from api.common.gms_apmgm_dependency import *


class ReportEditTemp(object):
    """
    Steps of this template:
    1. Do some settings in template group if the testing need.
    2. Select an appliance in the tree.
    3. Click the link edit and then goto appliance window
    4. Update the data in appliance window
    5. Back to GMS window and then click the refresh button
    6. Verfity the data has been updated from the appliance
    author: llei 
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        self.gms_data_column = []
        self.vxoa.el = self.vxoa.be.el['vxoa_conf_route_policy']
        self.vxoa.tb(index=self.vxoa.el['table hdr_prio'])
    
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
    
    def temp_config(self):
        #Template config
        pass
    
    def vxoa_config(self):
        #VXOA config
        pass
        
    def config_hl_before(self):
        #Got the hightlight data in GMS page
        pass
    
    def config_hl_after(self):
        #Got the hightlight data in VXOA page
        pass
        
    def restore(self):
        #Hook the 'restore' method for adding additional restore settings.
        self.tg.switchTempGroup(self.tg.el['default_temp_group'])
        self.tg.deselectAllTemplates()
    
    def get_gms_data(self):
        self.gms_data = self.report.tb.data(columns = self.gms_data_column,included=self.gms_column_include)
        
    def get_app_data(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(LoginGms().login())
        self.vxoa = ApplianceMgmtAp()
        self.tg = TemplateGroupsGms()
        self.gms_column_include = False
        self.init()
        self.menu = MenuGms()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.tree = DynaTreeGms()
        
    def reportEditTemp(self,config_req=False):
        self.step.genStep("Select one appliance")
        sp1 = ApMgmGlobals.getAppliance()
        sp1_name = sp1['name'].upper()
        sp1_ip = sp1['mgmt_addr']
        self.tree.select("%s (%s)" % (sp1_ip, sp1_name))
        self.step.genInfo('IP: %s , Name: %s.' % (sp1_ip, sp1_name))
        self.config_req = config_req
        self.before()
        if self.config_req:
            self.step.genStep("Click '%s' link." % self.report.el['text def_link_template'])
            self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
            
            self.groupname = genRandomChar('alphabet', 8)
            self.step.genStep("Create a new template group %s" % self.groupname)
            self.tg.addTempGroup(self.groupname)
            
            self.step.genStep("Configure a template")
            self.temp_config()
            
            self.step.genStep("Apply the template to all appliances")
            self.tg.applyTemp(self.tg.activeTemplate())
            TabNavGms().switch(self.report.menu_nav[1])
        
        if 'button def_select_an_action' in self.report.el:
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
            self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        else:
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        
        gms_data = self.report.tb.data()
        self.step.genStep("Click the link edit and then goto appliance window")
        self.row_ran = random.randint(1,len(gms_data))
        self.config_hl_before()
        self.report.tb.select(column=self.report.el['table edit'],row=self.row_ran,click=1)
        
        self.sel = Sel()
        self.all_win = self.sel.getAllWindows() 
        self.sel.switchWindow(self.all_win[1])
        time.sleep(20)
        
        self.step.genStep("The appplicance name of new link is consisted with the selected in gms page")
        headerstatus = self.vxoa.be.icon(attr=self.vxoa.be.el['vxoa_common_element']['icon appliance_name'])
        time.sleep(5)
        self.appliance_name = headerstatus.text
        self.step.genInfo('self.appliance_name: %s.' % self.appliance_name)
        self.step.genInfo('app_name: %s.' % sp1_name)
        assert_true(sp1_name in self.appliance_name)
        
        self.config_hl_after()
        
        self.step.genStep("Update the data in appliance window")
        self.vxoa_config()
        self.get_app_data()
        
        self.step.genStep("Back to GMS window and then click the refresh button")
        self.sel.switchWindow(self.all_win[0])
        if 'button def_select_an_action' in self.report.el:
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
            self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        else:
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        
        self.step.genStep("Verfity the data has been updated from the appliance")
        self.get_gms_data()
        self.step.genInfo('gms_data: %s. app_data: %s.' % (self.gms_data, self.app_data))
        assert_true(assertRecordsEqual(self.gms_data, self.app_data))
        
        self.after()
        
    def tearDown(self):
        try:
            self.sel.switchWindow(self.all_win[0])
            self.step.genStep("Restore the settings.")
            self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
            self.restore()
            self.tg.applyTemp(self.tg.activeTemplate())
            self.tg.delTempGroup()
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
