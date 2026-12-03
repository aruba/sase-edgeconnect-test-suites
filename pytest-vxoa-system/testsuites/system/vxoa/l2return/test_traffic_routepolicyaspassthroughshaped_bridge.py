import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_routepolicy_passthroughshaped_bridge,
    pytest.mark.skip()
]
class TestRoutePolicyPassThroughShapedBridge(ConfigurationCli, TestCase):
    """
    Test functionality using default route policy as  pass through shaped .
    VXOA-3840 Test functionality using default route policy as  pass through shaped
    Mode:Bridge
    author: skandula
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # SPs
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex('c'))
        # TGs
        self.tgs_name = ['skl2-tgc', 'skl2-tga']
        self.tgs = createSpecificTgInfos(self.tgs_name)

    def test_routepolicy_passthroughshaped_bridge(self):
        self.__configuration()
        time.sleep(15)
        self.__verifyL2Return()

    def __configuration(self):
        self.step.genStep('Delete existing Route Policies ')
        deleteRoutePolicies(self.spsession)

        self.step.genStep("Config default route policy with action as pass through shaped")
        self.spsession.execute("route-map map1 10 match matchstr any")
        self.spsession.execute("route-map map1 10 set pass-through shaped")

        self.step.genStep('Enable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender enable")
        self.spsession.execute("write memory")

    def __verifyL2Return(self):
        self.step.genStep('Generate traffic from tgc to tga')
        pingAbort(self.tgs[0])
        self.tgs[0]["tgsess"].execute('rm /tmp/vxoa-3840.txt -f')
        cmd = "nohup tcpdump -i eth1 host %s -c 10 -B 4096 > /tmp/vxoa-3840.txt &" % self.tgs[1]['datapath_ip']
        self.tgs[0]["tgsess"].execute(cmd)

        ret_p = self.tgs[0]["tgsess"].execute("ping %s -c 10" % self.tgs[1]['datapath_ip'])
        time.sleep(20)
        self.step.genInfo(ret_p)

        self.step.genStep('Verify flow')
        self.spsession.execute("sh active-flows")

        self.tgs[0]["tgsess"].execute("killall tcpdump")
        ret_t = self.tgs[0]["tgsess"].execute("cat /tmp/vxoa-3840.txt")

        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")

        self.step.genInfo(("ret_t.count('skl2-tgc > " + lab_credentials.get('ip_1110') + "')==10"))
        assert_true(ret_t.count(('skl2-tgc > ' + lab_credentials.get('ip_1110'))) == 10)

        self.step.genInfo("ret_t.count('ICMP echo request')==10")
        assert_true(ret_t.count('ICMP echo request') == 10)

        self.step.genInfo("ret_t.count('ICMP echo reply')==0")
        assert_true(ret_t.count('ICMP echo reply') == 0)

        self.step.genInfo("ret_p.count('Time to live exceeded')==10")
        assert_true(ret_p.count('Time to live exceeded') == 10)

    def tearDown(self):
        try:
            self.step.genStep("Abort traffic and Close tgs")
            pingAbort(self.tgs[0])
            deleteRoutePolicies(self.spsession)
            clearAllTgInfos(self.tgs)
            self.spsession.execute("system passthru-to-sender disable")
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
