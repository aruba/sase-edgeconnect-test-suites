from api.common.gms_dependency import *

class GmsZeroTouchProvisioningTemp(object):
    """
    Steps of this template:
    1. Remove appliance from Orchestrator
    2. Remove appliance from Portal
    3. Remove files from appliance and reboot empty-db appliance
    4. Get Serial number from appliance and add it to Portal Provision
    5. Add deployment profiles from Orchestrator
    6. From Discovered Appliances tab, approve the appliance and apply configurations
    7. Verify configurations
    
    author: rwei
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        pass
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gmsrest = GmsRest()
        self.portal = PortalRest()
        self.appliance = ApMgmGlobals.getApplianceByIndex('A')
        self.params = GmsTestGlobals.getTestbed().testbed['parameters']
        self.menu = Menu()
        self.dp = DeploymentProfiles()
        self.da = DiscoveredAppliances()
        self.cw = ConfigurationWizard()
        self.gms_wan_labels = list(self.gmsrest.getWANLabels().keys())
        self.gms_lan_labels = list(self.gmsrest.getLANLabels().keys())
        self.init()
        self.hostname = self.appliance['name']
        self.serial = applianceGetBySp(RestURL.SYSTEM_INFO, self.appliance)['serial'].replace('-','')
        
    def before(self):
        pass
        
    def removeAppliancesFromOrch(self):
        self.step.genStep('Remove overlays from Orchestrator')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep('Remove appliance from Orchestrator')
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['serial'].replace('-', '') == self.serial:
                deleteGmsRestSession(GmsRestURL.APPLIANCE_NEPK % app['nePk'])
    
    def removeAppliancesFromPortal(self):
        self.step.genStep('Remove appliance from Portal')
        self.portal.deleteAppliancesBySerial(self.drive_data['account'][0], self.serial)
        self.portal.deleteProvisionAppliancesBySerial(self.drive_data['account'][0], self.serial)
    
    def removeFilesfromAppliance(self):
        self.step.genStep('Remove files from appliance and reboot empty-db appliance')
        ses = ApplianceSession(self.appliance)
        applianceCliToShell(ses)
        ses.execute('cd /var/opt/tms')
        ses.execute('rm -f .portal_* .token .usewizard .uuid_file*')
        applianceShellToCli(ses)
        ses.execute('write memory')
        self.step.genStep('Reboot empty-db appliances')
        ses.sendline('reboot empty-db\r')
        time.sleep(30)
        ses.close()
    
    def addSerialToPortal(self):
        self.step.genStep('Add Serial number to Portal Provision')
        self.portal.addProvisionAppliances(self.drive_data['account'][0], [self.serial])
    
    def configExtra(self):
        pass
    
    def configDeploymentProfile(self):
        self.step.genStep('Add Deployment Profile')
        self.gmsrest.delDeploymentProfile()
        self.menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        self.dp_name = genRandomChar('alphabet', 8)
        self.dp.addProfile(self.dp_name)
        self.dp.be.button(ui_name=self.mode, section=self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath).click(1)
        """
        if self.mode == 'Router':
            mode_container = self.dp.be.icon(attr=self.dp.el['icon router_layout']).xpath
        elif self.mode == 'Bridge':
            mode_container = self.dp.be.icon(attr=self.dp.el['icon bridge_layout']).xpath
        """
        bw_container = self.dp.be.icon(attr=self.dp.el['icon bw_container'], ignore_hidden=True).xpath
        self.dp.configIfShaper([[100000,100000]])
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox bwlic_ob'], section=bw_container).set(100000)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox bwlic_ib'], section=bw_container, num=2).set(100000)
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click(1)
        self.dp.waitWaitingDialogInvisiable()
    
    def waitForDiscovering(self):
        self.step.genStep('Wait For Discovering')
        i = 0
        while i < 40:
            if [x for x in getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED) if x['applianceInfo']['reachabilityStatus'] == 1 and x['applianceInfo']['serial'].replace('-','') == self.serial]:
                break
            i += 1
            self.step.genInfo('Wait For Discovering: %s' % i)
            time.sleep(15)
        assert_true(i < 40)
    
    def approveAppliance(self):
        self.step.genStep('Approve Appliance')
        self.menu.open(self.da.menu_nav[0], self.da.menu_nav[1])
        time.sleep(10)
        self.step.genInfo('Discovered Appliance: %s' % self.da.tb.data())
        self.da.be.inputbox(ui_name=self.da.el['inputbox def_search'], ignore_hidden=True).set(self.serial)
        self.da.tb.select(row=1, column=self.da.el['table approve'], click=10)
        
    def configurationWizardBasic(self):
        self.step.genStep('Configuration Wizard Basic')
        self.cw.be.wait(300).until(self.cw.be.ec.invisibility_of_element_located(self.cw.be.icon(attr=self.cw.el['icon loading']).xpath))
        self.cw_section = self.cw.be.icon(attr=self.cw.el_appliance['icon whole_page'],ignore_hidden=True).xpath
        self.cw.be.inputbox(ui_name=self.cw.el_appliance['inputbox def_hostname'],axes='following-sibling',section=self.cw_section).set(self.hostname)
        self.cw.be.inputbox(ui_name=self.cw.el_appliance['inputbox def_pwd'],axes='following-sibling',section=self.cw_section).set(self.appliance['password'])
        self.cw.be.inputbox(ui_name=self.cw.el_appliance['inputbox def_conf_pwd'],axes='following-sibling',section=self.cw_section).set(self.appliance['password'])
        self.cw.be.link(ui_name=self.cw.el_appliance['link next'],section=self.cw_section).click(3)
        
    def configurationWizardDeployment(self):
        self.step.genStep('Configuration Wizard Deployment')
        self.cw.be.select(ui_name=self.cw.el_deployment['select profile_name'],section=self.cw_section).set(self.dp_name)
        if self.mode == 'Router':
            self.cw.configRouterInterfaces(self.cfg_deployment)
            if len(self.cfg_deployment[1]) == 2:
                self.cw.configIfShaper([[100000,100000],[100000,100000]])
        elif self.mode == 'Bridge':
            self.cw.configBridgeInterfaces(self.cfg_deployment)
        self.cw.be.link(ui_name=self.cw.el_deployment['link next'],section=self.cw_section).click(3)
        
    def configurationWizardSubnet(self):
        self.step.genStep('Configuration Wizard Subnet')
        self.cw.be.link(ui_name=self.cw.el_subnet['link next'],section=self.cw_section).click(3)
        
    def configurationWizardOverlay(self):
        self.step.genStep('Configuration Wizard Overlay and Template')
        self.cw.be.checkbox(ui_name=self.cw.el_overlay['checkbox def_default'], section=self.cw_section).set(False)
        self.cw.be.link(ui_name=self.cw.el_overlay['link apply'],section=self.cw_section).click(3)
        
    def configurationWizardSummary(self):
        self.step.genStep('Configuration Wizard Summary')
        time.sleep(120)
        self.cw.be.icon(attr=self.cw.el_close['icon close'],section=self.cw_section).click()
        
    def waitForSynchronizing(self):
        self.step.genStep('Wait For Synchronizing')
        i = 0
        while i < 40:
            if [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['state'] == 1 and x['serial'].replace('-','') == self.serial]:
                break
            i += 1
            self.step.genInfo('Wait For Synchronizing: %s' % i)
            time.sleep(15)
        assert_true(i < 40)
        
    def verifyHostname(self):
        self.step.genStep('Verify Hostname')
        hostname = applianceGetBySp(RestURL.HOSTNAME, self.appliance)
        self.step.genInfo('Expected Hostname: %s Actual Hostname: %s' % (self.hostname, hostname['hostname']))
        assert_equal(self.hostname, hostname['hostname'])
        
    def verifyDeployment(self):
        self.step.genStep('Verify Deployment')
        self.rest_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.appliance)
        if self.mode == 'Router':
            rest_data = self.cw.parseRouterRest(self.rest_deployment)
        elif self.mode == 'Bridge':
            rest_data = self.cw.parseDeploymentBridgeRest(self.rest_deployment)
        self.step.genInfo('Expected Deployment: %s Actual Deployment: %s' % (self.exp_deployment, rest_data))
        for m,n in zip(self.exp_deployment, rest_data):
            assert_true(assertRecordsEqual(m,n))
        
    def verifyLabels(self):
        self.step.genStep('Verify Labels')
        app_wan_labels = self.cw.parseWANLabels(self.rest_deployment)
        app_lan_labels = self.cw.parseLANLabels(self.rest_deployment)
        self.gms_wan_labels.append('None')
        self.gms_lan_labels.append('None')
        self.step.genInfo('WAN Labels: %s LAN Labels: %s' % (app_wan_labels, app_lan_labels))
        assert_true(assertRecordsEqual(app_wan_labels, self.gms_wan_labels))
        assert_true(assertRecordsEqual(app_lan_labels, self.gms_lan_labels))
        
    def verifyLicense(self):
        self.step.genStep('Verify License')
        rest_lic = applianceGetBySp(RestURL.SPPORTAL_REGISTER, self.appliance)
        self.step.genInfo('License Rest: %s' % rest_lic)
        assert_equal(self.drive_data['account'][0], rest_lic['account'])
        assert_true(rest_lic['registered'])
        assert_true(rest_lic['enabled'])
        
    def verifyExtra(self):
        pass
        
    def restore(self):
        pass
        
    def gmsZeroTouchProvisioning(self):
        self.before()
        self.removeAppliancesFromPortal()
        self.removeAppliancesFromOrch()
        self.addSerialToPortal()
        self.removeFilesfromAppliance()
        self.configExtra()
        self.configDeploymentProfile()
        self.waitForDiscovering()
        self.approveAppliance()
        self.configurationWizardBasic()
        self.configurationWizardDeployment()
        self.configurationWizardSubnet()
        self.configurationWizardOverlay()
        self.configurationWizardSummary()
        self.waitForSynchronizing()
        self.verifyHostname()
        self.verifyDeployment()
        self.verifyLabels()
        self.verifyLicense()
        self.verifyExtra()
        
    def tearDown(self):
        try:
            self.restore()
            discovered = getGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED)
            sp_rest = [x for x in discovered if x['applianceInfo']['reachabilityStatus'] == 1]
            if sp_rest:
                group_id = [x for x in getGmsRestSession(GmsRestURL.GMS_GROUP) if x['subType'] == 3][0]['id']
                postGmsRestSession(GmsRestURL.APPLIANCE_DISCOVERED_APPROVE_ID % sp_rest[0]['id'], {'id': group_id})
                time.sleep(60)
                app_nodes = getGmsRestSession(GmsRestURL.APPLIANCE)
                app_nepks = [x['nePk'] for x in app_nodes]
                postGmsRestSession(GmsRestURL.BROADCASTCLI,{"neList":app_nepks,"cmdList":["system router rtr1 dhcp vlan 0","system router rtr1 dhcp vlan 0 security-mode 0"]})
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
