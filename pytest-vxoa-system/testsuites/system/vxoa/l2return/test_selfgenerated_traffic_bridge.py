import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
import pdb
pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_selfgenerated_traffic_bridge
]

class TestSelfgeneratedTrafficBridge(ConfigurationCli, TestCase):
    """
    vxoa-3812:Test Self-generated traffic in Bridge Mode after enabling the Alwayssendpassthroughtraffictosender.
    Test Self-generated traffic after enabling the Alwayssendpassthroughtraffictosender.
    Mode : Bridge
    author: skandula
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex('c'))
        self.tgs = createSpecificTgInfos(['skl2-tgc'])
        self.wanem_sess = createWanemCliSession(0)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.vxc_bvi0 = self.tb_para['SP3_APPIP'] 
        self.wanem_mgmt0 = self.tb_components['skl2-wanem1']['mgmt_addr']
        self.wanem_eth5 = self.tb_para['wanem-eth5'] 
        self.vxoa_version = getApplianceVersion(self.spsession, "first_3d_int")
        self.beyond82 = compareApplianceVersion(self.spsession, '8.2')

    def test_SelfgeneratedTrafficBridge(self):
        self.__configL2Return('disable')
        self.__configuration()
        self.__configL2Return('enable')
        time.sleep(5)
        self.__verifyL2Return()

    def __configuration(self):
        self.step.genStep('Delete existing Route Policies ')
        deleteRoutePolicies(self.spsession)
        self.step.genStep("configure default route policy with action as pass through unshaped")
        self.spsession.execute("route-map map1 10 match protocol ip any any")
        self.spsession.execute("route-map map1 10 set pass-through unshaped")
        if 0 < self.vxoa_version <= 816:
            self.spsession.execute(("ip datapath route " + lab_credentials.get('ip_1115') + " /24 " + lab_credentials.get('ip_1116') + " metric 10 if bvi0"))
            self.spsession.execute(("ip route " + lab_credentials.get('ip_1115') + " /24 " + lab_credentials.get('ip_1116') + " bvi0 1 0.0.0.0"))
        else:

            if not self.beyond82:
                self.spsession.execute(('subnet ' + lab_credentials.get('ip_1115') + '/24 advertize enable'))
            else:
                self.spsession.execute(('subnet ' + lab_credentials.get('ip_1115') + '/24'))
            self.spsession.execute(('subnet ' + lab_credentials.get('ip_1115') + '/24 nexthop ' + lab_credentials.get('ip_1116')))

    def __configL2Return(self, status='disable'):
        self.step.genStep('%s Always send pass through traffic to the sender' % status.capitalize())
        self.spsession.execute("system passthru-to-sender %s" % status)

    def __verifyL2Return(self):
        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")

        self.step.genStep('Self-generated traffic can pass after L2 Return enabled')

        self.step.genStep('Ping from skl2-vxc to skl2-wanem mgmt0')
        self.wanem_sess.execute("nohup tcpdump -e -i eth0 icmp -B 4096 > /tmp/vxoa-3812.txt &")
        ret1 = self.spsession.execute("ping %s -c 10" % self.wanem_mgmt0)
        time.sleep(10)
        self.step.genInfo(ret1)
        self.wanem_sess.execute("killall tcpdump")
        ret2 = self.wanem_sess.execute("cat /tmp/vxoa-3812.txt")
        self.step.genInfo(ret2)
        self.step.genInfo("ret1.count('ttl=64')=%s" % ret1.count('ttl=64'))
        assert_true(ret1.count("ttl=64") > 1)
        self.step.genInfo("ret2.count('ICMP echo reply')=%s" % ret2.count('ICMP echo reply'))
        assert_true(ret2.count("ICMP echo reply") > 1)

    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            self.wanem_sess.execute("killall tcpdump")
            self.spsession.execute("system passthru-to-sender disable")
            deleteRoutePolicies(self.spsession)
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
