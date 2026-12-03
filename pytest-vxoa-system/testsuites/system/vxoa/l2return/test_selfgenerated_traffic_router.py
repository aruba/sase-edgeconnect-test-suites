import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_selfgenerated_traffic_router,
    pytest.mark.skip()
]

class TestSelfgeneratedTrafficRouter(ConfigurationCli, TestCase):
    """
    Test Self-generated traffic after enabling the Alwayssendpassthroughtraffictosender.
    vxoa-3845:Test Self-generated traffic after enabling the Alwayssendpassthroughtraffictosender
    Mode:Router
    author: skandula
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex('b'))
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.tgs = createSpecificTgInfos(['skl2-tgb'])
        self.wanem_sess = createWanemCliSession(0)
        self.vxb_wan0 = self.tb_para['vxb-wan0-ip']
        self.wanem_mgmt0 = self.tb_components['skl2-wanem1']['mgmt_addr']
        self.wanem_eth3 = self.tb_para['wanem-eth3']
        self.vxoa_version = getApplianceVersion(self.spsession, "first_3d_int")
        self.wccp_adv = {}
        self.wccp_table = []
        self.rtrB1_g3 = self.tb_para['rtrB1-G3']  # <redacted-ip>
        self.service_group = [
            [51, self.rtrB1_g3, 'icmp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
            [52, self.rtrB1_g3, 'tcp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
            [53, self.rtrB1_g3, 'udp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable']
        ]
        self.exp_status = ["ACTIVE, DESIGNATED", "ACTIVE", "BACKUP, DESIGNATED", "BACKUP", "INIT, DESIGNATED", "INIT"]

    def test_SelfgeneratedTrafficRouter(self):
        self.__configL2Return('disable')
        self.__configuration()
        self.__configWCCP()
        assert_true(self.__verifywccpstatus())
        self.__configL2Return('enable')
        time.sleep(30)
        assert_true(self.__verifywccpstatus())
        self.__verifyL2Return()

    def __configuration(self):
        self.step.genStep('Delete existing Route Policies ')
        deleteRoutePolicies(self.spsession)
        self.step.genStep("configure default route policy with action as pass through unshaped")
        self.spsession.execute("route-map map1 10 match protocol ip any any")
        self.spsession.execute("route-map map1 10 set pass-through unshaped")
        if 0 < self.vxoa_version <= 816:
            self.spsession.execute(("ip datapath route " + lab_credentials.get('ip_1113') + " /24 " + lab_credentials.get('ip_1114') + " metric 10"))
        else:
            self.spsession.execute(('subnet ' + lab_credentials.get('ip_1113') + '/24 advertize enable'))
            self.spsession.execute(('subnet ' + lab_credentials.get('ip_1113') + '/24 nexthop ' + lab_credentials.get('ip_1114')))

    def __configWCCP(self):
        self.step.genStep("Disable WCCP")
        self.spsession.execute("wccp disable")
        time.sleep(5)
        self.step.genStep("Add WCCP service group and fill all information.")
        for sg in self.service_group:
            self.spsession.execute("no wccp %s" % sg[0])
            self.spsession.execute("wccp %s router %s protocol %s interface %s priority %s forwarding-method %s weight %s" % (sg[0],sg[1],sg[2],sg[3],sg[4],sg[5],sg[6]))
            self.spsession.execute("wccp %s assignment-method %s assignment-detail %s" % (sg[0],sg[7],sg[8]))
            self.spsession.execute("wccp %s compatibility-mode %s" % (sg[0],sg[9]))
            self.spsession.execute("wccp %s force-l2-return %s" % (sg[0],sg[10]))
            self.spsession.execute("wccp %s admin up" % sg[0])
        self.step.genStep("Enable WCCP")
        self.spsession.execute("wccp enable")
        time.sleep(90)
        self.spsession.execute("show wccp detail")

    def __wccp(self):
        response = self.spsession.execute("show wccp detail")
        logging.info("'show wccp detail' output is:\n %s" % response)
        items = response.split('\n')
        items.pop(0)
        for item in items:
            item = item.split(':')
            if len(item) == 2:
                header = item[0].strip()
                value = item[1].strip()
                self.wccp_adv[header] = value
            else:
                if re.findall(r'\d+\.', item[0].strip()):
                    self.wccp_adv[header] += '\n' + item[0].strip()

    def __verifywccpstatus(self):
        for i in range(30):
            self.step.genStep('Verify wccp status')
            self.__wccp()
            if self.wccp_adv['Oper State'] == 'ACTIVE, DESIGNATED' :
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10) 
        return False

    def __configL2Return(self, status='disable'):
        self.step.genStep('%s Always send pass through traffic to the sender' % status.capitalize())
        self.spsession.execute("system passthru-to-sender %s" % status)

    def __verifyL2Return(self):
        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")
        self.step.genStep('Self-generated traffic can pass after L2 Return enabled')

        self.step.genStep('Ping from skl2-vxb to skl2-wanem mgmt0')
        self.wanem_sess.execute("nohup tcpdump -e -i eth0 icmp -B 4096 > /tmp/vxoa-3845.txt &")
        ret1 = self.spsession.execute("ping %s -c 10" % self.wanem_mgmt0)
        time.sleep(10)
        self.step.genInfo(ret1)
        self.wanem_sess.execute("killall tcpdump")
        ret2 = self.wanem_sess.execute("cat /tmp/vxoa-3845.txt")
        self.step.genInfo(ret2)
        self.step.genInfo("ret1.count('ttl=64')=%s" % ret1.count('ttl=64'))
        assert_true(ret1.count("ttl=64") > 1)
        self.step.genInfo("ret2.count('ICMP echo reply')=%s" % ret2.count('ICMP echo reply'))
        assert_true(ret2.count("ICMP echo reply") > 1)

    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            self.spsession.execute("system passthru-to-sender disable")
            deleteRoutePolicies(self.spsession)
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
