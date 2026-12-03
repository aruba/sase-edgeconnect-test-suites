from api.common.gms_dependency import *
import session

class ReportRefreshTemp(object):
    """
    Steps of this template:
    1. Open templates tab and apply a specific template to all appliances.
    2. Switch to report tab and click on "Refresh from appliance" button.
    3. Verify the UI report data is consistent with Rest API.
    4. Click on "Refresh" button.
    5. Verify the UI report data is consistent with GMS database.
    6. Reboot appliance B.
    7. Click on "Refresh from appliance" button and verify warning message like "Failed to get data from few appliances. [<redacted-ip>]" is displayed.
    8. Verify the appliance B data is removed from UI report.
    9. Click on "Refresh" button again.
    10. Verify the GMS UI report data is consistent with that from step #5.
    *11. You can overload 'before', 'after' method to add more testing steps.
    
    Note: The variable names of "Refresh" button, refresh message should be defined as "button def_refresh", "text def_refresh_msg".
    author: yizhang
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.report = None
        
    def config(self):
        #Hook the 'config' method for generating settings to configure tempalte.
        pass
        
    def getGmsDB(self):
        #Hook the 'getGmsDB' method for getting data from GMS database.
        self.gms_db = self.report.parseNeConfig(selNeConfig(rest_url=self.report.rest))
        
    def getUIReport(self):
        #Hook the 'getUIReport' method for getting data from UI report.
        self.ui_rep = self.report.tb.data(columns=list(self.report.be.dict_filter(self.report.el,'table edit').values()), included=False)
        
    def getRest(self):
        #Hook the 'getRest' method for getting data from Rest API.
        rest1 = applianceGet(self.report.rest, other_app='no')
        rest2 = applianceGet(self.report.rest, other_app='yes')
        rest_config = [[self.app1['name'].upper(),rest1],[self.app2['name'].upper(),rest2]]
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
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        self.spsession = None
        self.exp_msg = self.report.be.el['common_element']['text fail_to_get_data'] % self.app2['name'].upper()
        
    def reportRefreshTemp(self, config_req=True):
        self.before()
        self.spsession = ApplianceSession(self.app2)
        self.config_req = config_req
        self.tree.select(self.tree.el['link tree_root'])
        if self.config_req:
            #Open templates tab and apply a specific template to all appliances.
            self.step.genStep('Open templates tab and apply a specific template to all appliances.')
            self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
            self.groupname = genRandomChar('alphabet', 8)
            self.step.genStep("Create a new template group %s" % self.groupname)
            self.tg.saveAsTempGroup(self.groupname)
            self.config()
            self.active_temp = self.tg.activeTemplate()
            self.tg.applyTemp(self.active_temp)
            self.step.genStep('Switch to report tab.')
            self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

        #Click on "Refresh from appliance" button.
        if 'button def_select_an_action' in self.report.el:
            self.step.genStep('Click on "Refresh from appliance" button and verify the refresh message.')
            self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
            self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
            self.report.waitProgressBarInvisiable()
            assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '')
            self.step.genStep('Sleep 2 minutes and verify the refresh message.')
            time.sleep(120)
            assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')

        #Verify the UI report data is consistent with Rest API.
        self.step.genStep('Verify the UI report data is consistent with Rest API.')
        self.getUIReport()
        self.getRest()
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))
        
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        time.sleep(120)
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')
        #Click on "Refresh" button
        self.step.genStep('Click on "Refresh" button and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '')
        #Verify the UI report data is consistent with GMS Database.

        self.step.genStep('Verify the UI report data is consistent with GMS Database.')
        self.getUIReport()
        self.getGmsDB()
        ui_rep_orig = self.ui_rep
        self.step.genInfo('GMS UI report data: %s, GMS database data: %s.' % (self.ui_rep, self.gms_db))
        assert_true(assertRecordsEqual(self.ui_rep, self.gms_db))
        self.step.genInfo('Rest data: %s, GMS database data: %s.' % (self.ap_rst, self.gms_db))
        assert_true(assertRecordsEqual(self.ap_rst, self.gms_db))
        
        #Reboot appliance B.
        self.tree.disselect(self.tree.el['link tree_root'])
        self.step.genStep('Reboot appliance "%s (%s)".' % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.tree.select("%s (%s)" % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.report.waitProgressBarInvisiable()
        rs = RebootShutdown()
        self.menu.open(rs.menu_nav[0],rs.menu_nav[1])

        rs.be.radiobutton(ui_name=rs.el['radiobutton def_reboot'],section=rs.el['section alert_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'],section=rs.el['section alert_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'], section=rs.el['section confirm_dialog']).click(2)
        self.tree.select(self.tree.el['link tree_root'])
        self.report.waitProgressBarInvisiable()
        
        #Click on "Refresh from appliance" button and verify warning message like "Failed to get data from few appliances. [<redacted-ip>]" is displayed.
        for i in range(10):
            if 'button def_select_an_action' in self.report.el:
                self.step.genStep('Click on "%s" button and verify warning message "%s" is displayed.' % (self.report.el['link refresh_from_app'],self.exp_msg))
                self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
                self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
            else:
                self.step.genStep('Click on "%s" button and verify warning message "%s" is displayed.' % (self.report.el['button def_refresh'],self.exp_msg))
                self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
            self.report.waitProgressBarInvisiable()
            msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
            if msg_bar.is_displayed():
                act_msg = msg_bar.text
                self.step.genInfo('Exp msg: %s, act msg: %s.' % (self.exp_msg, act_msg))
                assert_equal(self.exp_msg, act_msg)
                break
            time.sleep(3)
        if i == 9: assert_true(False, 'Msg "%s" is not displayed.' % self.exp_msg)
        
        #Verify the appliance B data is removed from APP UI report.
        self.step.genStep('Verify "%s (%s) data is removed from APP UI report."' % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        exp_app_ui_rep = [x for x in ui_rep_orig if self.app2['name'].upper() not in x]
        self.getUIReport()
        act_app_ui_rep = self.ui_rep
        self.step.genInfo('Exp app report: %s, act app report: %s.' % (exp_app_ui_rep, act_app_ui_rep))
        assert_true(assertRecordsEqual(exp_app_ui_rep, act_app_ui_rep))
        
        #Click on "Refresh" button again.
        if 'button def_select_an_action' in self.report.el:
            self.step.genStep('Click on "Refresh" button again.')
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
            self.report.waitProgressBarInvisiable()
        #Verify the GMS UI report data is consistent with the original data.
            self.step.genStep('Verify the GMS UI report data is consistent with the original data.')
            self.getUIReport()
            self.step.genInfo('Current GMS UI report: %s, original GMS UI report: %s.' % (self.ui_rep, ui_rep_orig))
            assert_true(assertRecordsEqual(self.ui_rep, ui_rep_orig))
        
        self.after()
        
    def tearDown(self):
        try:
            if self.spsession:
                session.waitForAppliancesToReboot([self.spsession])
                self.spsession.close()
                time.sleep(30)
            if self.config_req:
                self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
                time.sleep(10)
                self.restore()
                self.tg.applyTemp(self.active_temp)
                self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
