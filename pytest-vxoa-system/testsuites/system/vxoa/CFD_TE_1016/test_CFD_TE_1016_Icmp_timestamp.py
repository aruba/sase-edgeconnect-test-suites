import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials


pytestmark = [
    pytest.mark.test_CFD_TE_1016,
    pytest.mark.test_CFD_TE_1016_Icmp_timestamp
]
class test_CFD_TE_1016_Icmp_timestamp(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA: TE-1016 ICMP type based application names : Icmp_timestamp
    author: Natasha
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0] # Traffic Generator A
        self.tgb = self.tgs_info[1] # Traffic Generator B
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.acl_name = genRandomChar("alphabet", 8)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.port = None
        self.onlyTestTraffic = False
        self.policy = None
        self.tga['tgsess'].execute('ifdown eth0;ifup eth0')
        self.tgb['tgsess'].execute('ifdown eth1;ifup eth1')
        self.preshared_key = lab_credentials.get('ipsec_psk')
        self.beyond950 = compareApplianceVersion(self.spsessions[0], "9.5.0")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.init()

    def init(self):
        self.onlyTestTraffic = True
        self.app_definition_type = self.drive_data['app_definition_type'][5]
        self.protocol_name = "Icmp_timestamp"

    def before(self):
        self.configACLPolicy()
        self.configRoutePolicy()
        self.addLanRoutes()

    def addLanRoutes(self):
        self.step.genStep('Add LAN route on appliance A')
        #self.spsessions[0].execute('ip datapath route 0.0.0.0 /0 %s metric 10' % (self.tga['datapath_ip'].strip()))
        time.sleep(3)

        self.spsessions[0].execute('no subnet 0.0.0.0/0 nexthop %s' % self.tb_para["TG1_DPIP"])
        time.sleep(5)
        self.spsessions[0].execute('subnet 0.0.0.0/0 nexthop %s interface lan0 metric 50' % self.tb_para["TG1_DPIP"])
        self.spsessions[0].execute('subnet 0.0.0.0/0 nexthop %s dir any' % self.tb_para["TG1_DPIP"])
        self.spsessions[0].execute('write mem')
        time.sleep(5)

    def sendTafficDPI(self):
        for i,sess in enumerate(self.spsessions):
            sess.execute('active-flows reset-all')
        time.sleep(3)

        self.verifyFlowDetailsProtocol()

        self.abortFlows()

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def configACLPolicy(self):
        self.step.genStep('Add ACL policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep('Add acl policy on appliance %s ' % app)
            sess.execute('access-list %s 10 permit matchstr protocol:%s' % (self.acl_name, 'icmp'))
        time.sleep(3)

    def sendFlow(self):
        self.tgb_ses = self.tgb['tgsess']
        self.tgb_ses.execute('python3 send_icmp_flows.py &')
        time.sleep(15)

    def abortFlows(self):
        self.step.genStep('Stop existing ping flow(s)')
        pingAbort(self.tgb)
        pingAbort(self.tga)
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def verifyFlowDetailsProtocol(self, loops=10, priority='10'):
        self.step.genStep('Verify flow is displayed.')
        details_flag = 0

        for i in range(loops):
            self.step.genStep('Loop [%s]----Verify flow details.' % (i))
            self.sendFlow()

            details1 = self.getFlowDetailRest(col=3, val=self.protocol_name)['General']
            route_priority = None
            application = re.findall(r'(.*)\s', details1['Route']['Application'])
            dpi = re.findall(r'\((.*)\)', details1['Route']['Application'])
            self.step.genInfo('dpi:%s' % dpi)
            assert_equal(self.protocol_name.lower() , application[0].lower())
            assert_true(dpi[0] in 'dpi')
            self.step.genInfo('In the current flow detail, Expected Protocol: %s Expected Application: %s.' % (
                self.protocol_name, details1['Route']['Application']))
            self.step.genInfo(
                'Verification that the traffic go through the setting Route Policies matched acl.')

            details_flag = 1
            break

        if details_flag == 0:
            assert_true(False, "Don't find that the app definition match route rules in the current flow.")

        time.sleep(5)

    def after(self):
        self.deleteLanRoutes()
        self.deleteAllACLPolicies()

    def test_CFD_TE_1016_Icmp_timestamp(self):
        if self.beyond950:
            self.systemVxoaAvcAppDefinitionTemp()
        else:
            self.step.genStep('This test case is not appliacble for build before 9.5.0')

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            abortSendTrafficsByIperf(self.tgb, self.tga)
            self.step.genStep('Delete route policy on both appliance')
            deleteRoutePolicies(self.spsessions[0])
            deleteRoutePolicies(self.spsessions[1])
            self.deleteAllACLPolicies()
            self.deleteAllACLPolicies()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)