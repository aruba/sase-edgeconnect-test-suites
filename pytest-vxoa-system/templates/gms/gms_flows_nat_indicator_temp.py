from api.common.gms_apmgm_dependency import *

class GmsFlowsNATIndicatorTemp(object):
    """
    Steps of this template:
    1. Login source appliance
    2. Configure Route Policy by setting Tunnel/Destination with tunnel
    3. Configure NAT Policy on destinate appliance
    4. Generate icmp/tcp/udp flow
    5. Verify NAT indicator is not displayed in Current Flows/Application View/Network View on source appliance
    6. Verify NAT indicator is displayed in source ip of Current Flows/Application View/Network View on destinate appliance
    
    author: yizhang
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        self.src_sp = ApMgmGlobals.getAppliance()
        self.dst_sp = ApMgmGlobals.getOtherAppliance()
        self.nat = '1'
        self.non_nat = '2'
    
    def generateFlow(self):
        pinging(self.tgs[0], self.tgs[1])
        time.sleep(15)
        
    def abortFlow(self):
        pingAbort(self.tgs[0])
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.init()
        
    def gmsFlowsNATIndicatorTemp(self):
        self.step.genStep('Login source appliance.')
        assert_true(LoginAp(self.src_sp).login())
        
        self.route = RouteAp()
        self.step.genStep('Configure a route policy by setting %s with tunnel.' % self.route.el['table hdr_dest'])
        self.route.tb.delete()
        self.route.be.button(ui_name=self.route.el['button def_add_entry']).click(1)
        tunnels = self.route.getTunnelList(other_app='yes' if self.nat == '2' else 'no')
        tunnel_name = [x for x in tunnels if self.drive_data["route_policy_tcp"][1] in x][0]
        self.route.tb.set(value={self.route.el['table hdr_dest']:tunnel_name})
        self.route.be.button(ui_name=self.route.el['button def_apply']).click()
        self.route.waitWaitingDialogInvisiable()
        
        self.step.genStep('Configure an NAT policy on appliance "%s".' % self.dst_sp['name'])
        self.spsession = ApplianceSession(self.dst_sp)
        enableNATPolicy(self.spsession)
        
        self.step.genStep('Generate a flow.')
        self.tgs = createAllTgInfos()
        self.generateFlow()
        
        src_ip_nat = "%s NAT" %  GmsTestGlobals.getTestbed().testbed['parameters']['TG%s_DPIP' % self.nat].strip()
        src_ip = GmsTestGlobals.getTestbed().testbed['parameters']['TG%s_DPIP' % self.nat].strip()
        dst_ip = GmsTestGlobals.getTestbed().testbed['parameters']['TG%s_DPIP' % self.non_nat].strip()
        
        self.step.genStep('Login GMS.')
        LogoutAp().logout()
        LoginGms().login()
        
        self.step.genStep('Open flows tab.')
        flows = FlowsTabGms()
        menu = MenuGms()
        time.sleep(8)
        menu.open(flows.menu_nav[0], flows.menu_nav[1])
        TabNavGms().switch(flows.el['text tab_name'])
        
        src_app = "%s (%s)" % (self.src_sp['mgmt_addr'], self.src_sp['name'].upper())
        self.step.genStep('Select source appliance "%s".' % src_app)
        time.sleep(15)
        tree = DynaTreeGms()
        tree.select(src_app)
        flows.waitProgressBarInvisiable()
        
        self.step.genStep('Verify NAT indicator is not displayed.')
        entries = flows.data()
        assert_equal(len(entries), 1)
        assert_true(src_ip in entries[0])
        assert_true(dst_ip in entries[0])
        
        dst_app = "%s (%s)" % (self.dst_sp['mgmt_addr'], self.dst_sp['name'].upper())
        self.step.genStep('Select destinate appliance "%s".' % dst_app)
        tree.disselect(src_app)
        tree.select(dst_app)
        flows.waitProgressBarInvisiable()
        
        self.step.genStep('Verify NAT indicator is displayed: %s.' % src_ip_nat)
        entries = flows.data()
        assert_equal(len(entries), 1)
        assert_true(src_ip_nat in entries[0])
        assert_true(dst_ip in entries[0])
        
        self.step.genStep('Verify NAT details is correct.')
        rows = flows.data(exclude_orch=False, exclude_portal=False)
        row = [x for x in rows if src_ip_nat in x and dst_ip in x][0]
        index = rows.index(row) + 1
        flows.tb.select(row=index, column=flows.el['table detail'], click=1)
        nat_ui = flows.getFlowDetail(flows.el['link tab_natdetails'])
        flows.be.button(ui_name=flows.el['button close'], section=flows.be.icon(attr=flows.el['icon detail_btn']).xpath).click(2)
        nat_rs = flows.getFlowDetailRest(entries[0][1], other_app='yes' if self.nat == '1' else 'no')[flows.el['link tab_natdetails']]
        self.step.genInfo('nat_ui: %s, nat_rs: %s.' % (nat_ui, nat_rs))
        assert_equal(nat_ui, nat_rs)
        
        
    def tearDown(self):
        try:
            self.step.genStep('Stop the flow.')
            self.abortFlow()
            clearAllTgInfos(self.tgs)
            self.step.genStep('Disable NAT.')
            disableNATPolicy(self.spsession, '10')
            self.spsession.close()
            self.step.genStep('Delete the Route Policy.')
            LogoutGms().logout()
            assert_true(LoginAp(self.src_sp).login())
            self.route.menu.select()
            self.route.waitWaitingDialogInvisiable()
            self.route.tb.delete()
            self.route.be.button(ui_name=self.route.el['button def_apply']).click()
            self.route.waitWaitingDialogInvisiable()
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
