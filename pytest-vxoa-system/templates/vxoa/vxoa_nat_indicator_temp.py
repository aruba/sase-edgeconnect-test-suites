from api.common.apmgm_dependency import *
import inspect

class VxoaNATIndicatorTemp(object):
    """
    Steps of this template:
    1. Login source appliance
    2. Configure Route Policy by setting Tunnel/Destination with tunnel
    3. Configure NAT Policy on destinate appliance
    4. Generate icmp/tcp/udp flow
    5. Verify NAT indicator is not displayed in Current Flows/Network View on source appliance
    6. Verify NAT indicator is displayed in source ip of Current Flows/Network View on destinate appliance
    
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
        self.spsession = ApplianceSession(self.dst_sp)

    def vxoaNATIndicatorTemp(self):
        params = GmsTestGlobals.getTestbed().testbed['parameters']
        fname = inspect.getframeinfo(inspect.currentframe().f_back)[2]
        if 'ICMP' in fname: protocol = 'icmp'
        elif 'TCP' in fname: protocol = 'tcp'
        elif 'UDP' in fname: protocol = 'udp'
        reversed = 'no'
        if "Reverse" in fname: reversed = 'yes'
        
        self.step.genStep('Login source appliance.')
        assert_true(Login(self.src_sp).login())

        self.step.genStep('Configure a route policy by setting destination with tunnel.')
        self.spsession_src = ApplianceSession(self.src_sp)
        deleteRoutePolicies(self.spsession_src)
        tunnels = [x['alias'] for x in list(applianceGet(RestURL.TUNNELS, 'yes' if self.nat == '2' else 'no').values())]
        tunnel_name = [x for x in tunnels if self.drive_data["route_policy_tcp"][1] in x][0]
        self.spsession_src.execute("route-map map1 10 set tunnel %s" % tunnel_name)

        self.step.genStep('Configure an NAT policy on appliance "%s".' % self.dst_sp['name'])
        enableNATPolicy(self.spsession)
        
        self.step.genStep('Navigate to Current Flow page.')
        time.sleep(30)
        cf = CurrentFlows()
        
        self.step.genStep('Generate a flow.')
        self.tgs = createAllTgInfos()
        self.generateFlow()
        
        src_ip_nat = "%s NAT" %  GmsTestGlobals.getTestbed().testbed['parameters']['TG%s_DPIP' % self.nat].strip()
        src_ip = params['TG%s_DPIP' % self.nat].strip()
        dst_ip = params['TG%s_DPIP' % self.non_nat].strip()
        
        self.step.genStep('Current Flow: Verify NAT indicator is not displayed.')
        assert_true(cf.verifyCurrFlowsCount(6,5,1))
        entry = cf.data()
        assert_true([x for x in entry if src_ip in x])
        assert_true([x for x in entry if dst_ip in x])
        
        self.step.genStep('Network View: Verify NAT indicator is not displayed.')
        nv = NetworkView()
        nv.waitWaitingDialogInvisiable()
        time.sleep(3)
        entry = nv.ftb.data(columns=[nv.el['table ip1'], nv.el['table ip2'], nv.el['table protocol']])
        assert_true([x for x in entry if sorted([src_ip, dst_ip, protocol]) == sorted(x)])
        
        self.step.genStep('Login dest appliance.')
        Logout().logout()
        assert_true(Login(self.dst_sp).login())
        
        self.step.genStep('Current Flow: Verify NAT indicator is displayed: %s.' % src_ip_nat)
        cf.menu.select()
        cf.waitWaitingDialogInvisiable()
        assert_true(cf.verifyCurrFlowsCount(6,5,1))
        entry = cf.data()
        assert_true([x for x in entry if src_ip_nat in x])
        assert_true([x for x in entry if dst_ip in x])
        
        self.step.genStep('Verify NAT details is correct.')
        rows = cf.data(exclude_orch=False, exclude_portal=False)
        row = [x for x in rows if src_ip_nat in x and dst_ip in x][0]
        index = rows.index(row) + 1
        self.step.genInfo("Entry: %s, row: %s, index: %s." % (rows, row, index))
        if 'table detail' in list(cf.el.keys()):
            cf.tb.select(row=index, column=cf.el['table detail'], click=2)
        else:
            cf.tb.select(row=index, column=cf.el['table def_detail'], click=2)
        nat_ui = cf.getFlowDetail(cf.el['link tab_natdetails'])
        cf.be.button(ui_name=cf.el['button close'], section=cf.be.icon(attr=cf.el['icon detail_btn']).xpath).click(2)
        nat_rs = cf.getFlowDetailRest(entry[0][5], other_app='yes' if self.nat == '1' else 'no')[cf.el['link tab_natdetails']]
        self.step.genInfo('nat_ui: %s, nat_rs: %s.' % (nat_ui, nat_rs))
        assert_equal(nat_ui, nat_rs)
        
        self.step.genStep('Network View: Verify NAT indicator is displayed: %s.' % src_ip_nat)
        nv = NetworkView()
        nv.waitWaitingDialogInvisiable()
        time.sleep(3)
        entry = nv.ftb.data(columns=[nv.el['table ip1'], nv.el['table ip2'], nv.el['table protocol']])
        assert_true([x for x in entry if sorted([src_ip_nat, dst_ip, protocol]) == sorted(x)])
        
    def tearDown(self):
        try:
            self.step.genStep('Stop the flow.')
            self.abortFlow()
            clearAllTgInfos(self.tgs)
            Logout().logout()
            self.step.genStep('Delete the Route Policy.')
            deleteRoutePolicies(self.spsession_src)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Disable NAT.')
            disableNATPolicy(self.spsession, '10')
            self.spsession.close()
            Sel().quit()
