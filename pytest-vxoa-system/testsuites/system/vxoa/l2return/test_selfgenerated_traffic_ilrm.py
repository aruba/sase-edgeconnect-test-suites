import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
import pdb
pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_selfgenerated_traffic_ilrm
]

class TestSelfgeneratedTrafficIlrm(ConfigurationCli, TestCase):
    """
    Test Self-generated traffic after enabling the Alwayssendpassthroughtraffictosender.
    vxoa-3793:Test self-generated traffic after enabling the l2 return on inline-router mode
    Mode:ILRM
    author: skandula
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex('a'))
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.tgs = createSpecificTgInfos(['skl2-tga'])
        self.wanem_sess = createWanemCliSession(0)
        self.vxa_wan0 = self.tb_para['vxa-wan0-ip']
        self.vxa_lan0 = self.tb_para['vxa-lan0-ip']
        self.wanem_mgmt0 = self.tb_components['skl2-wanem1']['mgmt_addr']
        self.wanem_eth2 = self.tb_para['wanem-eth2'] 
        self.vxoa_version = getApplianceVersion(self.spsession, "first_3d_int")

    def test_SelfgeneratedTrafficIlrm(self):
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
            self.spsession.execute(("ip datapath route " + lab_credentials.get('ip_1109') + " /24 " + lab_credentials.get('ip_1111') + " metric 10"))
        else:
            self.spsession.execute(('subnet ' + lab_credentials.get('ip_1109') + '/24 advertize enable'))
            self.spsession.execute(('subnet ' + lab_credentials.get('ip_1109') + '/24 nexthop ' + lab_credentials.get('ip_1111')))

    def __configL2Return(self, status='disable'):
        self.step.genStep('%s Always send pass through traffic to the sender' % status.capitalize())
        self.spsession.execute("system passthru-to-sender %s" % status)

    def __verifyL2Return(self):
        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")

        self.step.genStep('Self-generated traffic can pass after L2 Return enabled')

        self.step.genStep('Ping from skl2-vxa to skl2-wanem mgmt0')
        self.wanem_sess.execute("nohup tcpdump -e -i eth0 icmp -B 4096 > /tmp/vxoa-3793.txt &")
        ret1 = self.spsession.execute("ping %s -c 10" % self.wanem_mgmt0)
        time.sleep(10)
        self.step.genInfo(ret1)
        self.wanem_sess.execute("killall tcpdump")
        ret2 = self.wanem_sess.execute("cat /tmp/vxoa-3793.txt")
        self.step.genInfo(ret2)
        self.step.genInfo("ret1.count('ttl=64')=%s" % ret1.count('ttl=64'))
        assert_true(ret1.count("ttl=64") > 1)
        self.step.genInfo("ret2.count('ICMP echo reply')=%s" % ret2.count('ICMP echo reply'))
        assert_true(ret2.count("ICMP echo reply") > 1)

    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            self.__configL2Return('disable')
            deleteRoutePolicies(self.spsession)
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
