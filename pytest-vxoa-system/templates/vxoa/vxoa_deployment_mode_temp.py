from api.common.apmgm_dependency import *
import copy

class VxoaDeploymentModeTemp(object):
    """
    Steps of this template:
    1. Switch to the target mode with specific configuration
    2. Apply configuration and reboot appliance if needed
    3. Navigate to 'Interfaces' page, verify the interfaces data is equal to rest api.
    4. Navigate to 'Routes' page, verify the routes data is equal to rest api.
    5. Navigate to 'Deployment' page, verify the deployment data is equal to rest api.
    6. Restore the appliance to bridge mode with original configuration, and repeat the above steps.
    
    author: rwei
    """
    
    def init(self):
        #Overload the 'init' method to initialize variable
        #self.reboot: need reboot after applying?
        #self.mode: target mode
        #self.new_conf: specific configuration
        self.reboot = True
        self.mode = self.dep.el['button def_bridge']
        self.new_conf = None
        
    def extraConfig(self):
        #Hook the 'extraConfig' method for adding extra configuration.
        pass
        
    def extraVerify(self):
        #Hook the 'extraVerify' method for adding extra verification.
        pass
        
    def configAndVerify(self, mode, ips):
        self.step.genStep("Change mode to '%s' with configuration %s" % (mode, ips))
        self.dep.be.button(ui_name=mode, section=self.dep.be.icon(attr=self.dep.el['icon page_content']).xpath).click()
        if mode == self.dep.el['button def_bridge']:
            self.dep.configBridgeInterfaces(ips)
            shaper_num = len(ips[0])
            if len(ips) >= 2: shaper_num += len(ips[1])
            if len(ips) == 3: shaper_num += len(ips[2])
        elif mode == self.dep.el['button def_router']:
            self.dep.configRouterInterfaces(ips)
            shaper_num = len(ips[1])
        else:
            self.dep.configServerInterfaces(ips)
            shaper_num = 1
        ifshaper = self.old_rest_dict['sysConfig']['maxBW']/shaper_num
        self.dep.configIfShaper([[ifshaper, ifshaper] for x in range(shaper_num)])
        self.extraConfig()
        
        self.step.genStep("Click Apply button")
        self.dep.be.button(ui_name=self.dep.el['button def_apply']).click()
        if self.reboot:
            time.sleep(2)
            self.step.genStep("Click confirm button and wait")
            self.dep.waitWaitingDialogInvisiable(60)
            assert_true(self.dep.be.button(ui_name=self.dep.el['button confirm_dialog_ok'], section=self.dep.el['section confirm_dialog']).is_displayed())
            self.dep.be.button(ui_name=self.dep.el['button confirm_dialog_ok'], section=self.dep.el['section confirm_dialog']).click(3)
            assert_true(self.dep.waitForReboot())
            self.step.genStep("Login again")
            assert_true(Login().login())
        else:
            #msg_bar = self.dep.be.icon(attr=self.dep.be.el['common_element']['icon global_msg'])
            #self.dep.be.wait(120).until(self.dep.be.ec.text_to_be_present_in_element(msg_bar.xpath, self.dep.el['text apply_msg']))
            self.dep.waitWaitingDialogInvisiable(60)
        
        time.sleep(45)
        self.step.genStep("Verify interface settings by rest api")
        self.inf.menu.select()
        self.inf.waitWaitingDialogInvisiable()
        inf_rest = self.inf.parseInterfacesRest(applianceGet(RestURL.NETWORK_INTERFACES))
        inf_webui1 = self.inf.htb.data()
        inf_webui2 = self.inf.dtb.data()
        self.step.genInfo("WebUI: %s. RestAPI: %s." % ([inf_webui1, inf_webui2], inf_rest))
        assert_true(assertRecordsEqual(inf_webui1,inf_rest[0]))
        assert_true(assertRecordsEqual(inf_webui2,inf_rest[1]))
        
        #self.step.genStep("Verify routes settings by rest api")
        #self.routes.menu.select()
        #rest_dict = applianceGet(RestURL.NETWORK_ROUTES)
        #mgmt_route_rest = self.routes.parseMgtRoutesRest(rest_dict)
        #mgmt_route_webui = self.routes.mgmt_tb.data(columns=[''],included=False)
        #self.step.genInfo("Management Table. WebUI: %s. RestAPI: %s." % (mgmt_route_webui,mgmt_route_rest))
        #assert_true(assertRecordsEqual(mgmt_route_webui,mgmt_route_rest))
        self.step.genStep("Verify current deployment mode")
        self.dep.menu.select()
        self.dep.waitWaitingDialogInvisiable()
        dep_rest = applianceGet(RestURL.DEPLOYMENT)
        btn_attr = self.dep.be.button(ui_name=mode, section=self.dep.be.icon(attr=self.dep.el['icon page_content']).xpath).attr_class
        assert_true(self.dep.be.el['common_element']['icon active_status'] in btn_attr)
        self.step.genStep("Verify deployment settings by rest api")
        if mode == self.dep.el['button def_bridge']:
            new_rest = self.dep.parseBridgeRest(dep_rest)
        elif mode == self.dep.el['button def_router']:
            new_rest = self.dep.parseRouterRest(dep_rest)
        else:
            new_rest = self.dep.parseServerRest(dep_rest)
        self.step.genInfo("Expected: %s. Actual: %s" % (ips, new_rest))
        for m,n in zip(ips, new_rest):
            if mode == self.dep.el['button def_server']:
                assert_equal(m,n)
            else:
                assert_true(assertRecordsEqual(m,n))
        self.extraVerify()
        
    def genWLB(self):
        return random.choice(self.wan_labels)
        
    def genLLB(self):
        return random.choice(self.lan_labels)
        
    def genIPNH(self):
        prefix = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip = "%s.10/24" % prefix
        nh = "%s.1" % prefix
        return [ip,nh]
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.inf = ConfInterfaces()
        #self.routes = ConfRoutes()
        self.dep = ConfDeployment()
        
    def vxoaDeploymentModeTemp(self):
        self.step.genStep("Get original deployment configuration")
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.wan_labels = self.dep.parseWANLabels(self.old_rest_dict)
        self.lan_labels = self.dep.parseLANLabels(self.old_rest_dict)
        self.init()
        self.configAndVerify(self.mode, self.new_conf)
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, {'sysConfig':self.old_rest_dict['sysConfig'], 'modeIfs':self.old_rest_dict['modeIfs'], 'dpRoutes':self.old_rest_dict['dpRoutes']})
            if not validate['err']:
                appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.old_rest_dict['sysConfig'], 'modeIfs':self.old_rest_dict['modeIfs'], 'dpRoutes':self.old_rest_dict['dpRoutes']})
            if validate['rebootRequired']:
                spsession = ApplianceSession(ApMgmGlobals.getAppliance())
                rebootApp(spsession, wait_time=1)
                spsession.close()
