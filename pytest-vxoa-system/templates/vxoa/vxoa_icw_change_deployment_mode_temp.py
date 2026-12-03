from api.common.apmgm_dependency import *

class VxoaIcwChangeDeploymentModeTemp(object):
    """
    Steps of this template:
    1. Set depolyment mode
    2. Set appliance IP, Mask, Next Hop
    3. Click Apply button
    4. Click Reboot button in the confirm dialog
    5. Wait for appliance coming up
    6. Verify appliance can be login sucessfully
    7. Verify the deployment settings are consistent with that from Rest URL
    8. Restore the system mode
    
    *9. You can overload 'before' and 'after' method to add more testing steps.
    
    author: rwei
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define 'self.conf' to define test setting.
        #self.conf = [[mode1, setting1],[mode2, setting2]]
        self.conf = None
        
    def before(self):
        #Hook the 'before' method for adding additional operations before testing.
        pass
    
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        self.page.closeCfgWizard()
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfWizardDeployment()
        self.orig_rest = applianceGet(RestURL.DEPLOYMENT)
        self.lanlabels = self.page.parseLANLabels(self.orig_rest)
        self.wanlabels = self.page.parseWANLabels(self.orig_rest)
        self.orig_mode = 'bridge'
        self.init()
        
    def vxoaIcwChangeDeploymentModeTemp(self):
        self.before()
        
        for i, c in enumerate(self.conf):
            mode = c[0]
            ips = c[1]
            if i != 0:
                self.page.nextToCfgTab(self.page.el['text step7_desc'])
            self.step.genStep("Change mode to '%s' with configuration %s" % (mode, ips))
            self.page.be.button(ui_name=mode, section=self.page.be.icon(attr=self.page.el['icon page_content']).xpath).click(1)
            if mode == self.page.el['button def_bridge']:
                self.page.configBridgeInterfaces(ips)
                shaper_num = len(ips[0])
                if len(ips) == 2:
                    shaper_num += len(ips[1])
            elif mode == self.page.el['button def_router']:
                self.page.configRouterInterfaces(ips)
                shaper_num = len(ips[1])
            else:
                self.page.configServerInterfaces(ips)
                shaper_num = 1
            self.page.configIfShaper([self.orig_rest['sysConfig']['maxBW']/shaper_num for x in range(shaper_num)])
            
            self.step.genStep('Click "Apply & Next", and close wizard.')
            self.page.be.icon(attr=self.page.el['icon btn_next']).click(15)
            self.page.waitWaitingDialogInvisiable()
            time.sleep(10)
            self.page.waitWaitingDialogInvisiable()
            self.page.be.icon(attr=self.page.be.el['common_element']['icon dlg_titlebar_close'], section=self.page.el['text def_dlg_name']).click(4)
            
            self.step.genStep('Wait for appliance reboot.')
            self.page.waitForReboot()
            self.step.genStep('Login appliance again.')
            assert_true(Login().login())
            self.step.genStep('Get deployment data from rest api, Verify all settings are the same to rest api.')
            if mode == self.page.el['button def_bridge']:
                new_rest = self.page.parseBridgeRest(applianceGet(RestURL.DEPLOYMENT))
            elif mode == self.page.el['button def_router']:
                new_rest = self.page.parseRouterRest(applianceGet(RestURL.DEPLOYMENT))
            else:
                new_rest = self.page.parseServerRest(applianceGet(RestURL.DEPLOYMENT))
            self.step.genInfo("Expected: %s. Actual: %s" % (ips, new_rest))
            for m,n in zip(ips, new_rest):
                assert_true(assertRecordsEqual(m,n))
        self.after()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(ApMgmGlobals.getAppliance())
            setSystemMode(spsession, self.orig_mode)
            spsession.close()
