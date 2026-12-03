import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslAppliancePrepareQuick
]
class SslAppliancePrepareQuick(FlowsHelpers,TestCase):
    """
    VXOA-43691:Configure the appliances for the SSL proxy testing
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]['tgsess']  # Traffic Generator A
        self.tgb = self.tgs[1]['tgsess']  # Traffic Generator B
        self.auto1spa_bvi0 = self.tb_para['SP1_APPIP']
        self.auto1spb_bvi0 = self.tb_para['SP2_APPIP']
        self.wanem=createWanemCliSession()

    def test_SslAppliancePrepareQuick(self):
        self.step.genStep("Configure SP1 with a tunnel,ACL and route-map")
        self.step.genStep("Set logging to LOG_NOTICE to run the test after")
        deleteTunnel(self.spsessions)
        self.spsessions[0].execute("logging local notice")

        self.step.genStep("Create subnets for the ACL")
        local_subnet=re.sub(r'\.(\d+)$','.0',self.auto1spa_bvi0)
        remote_subnet=re.sub(r'\.(\d+)$','.0',self.auto1spb_bvi0)

        self.step.genStep("Configure ACL")
        self.spsessions[0].execute("access-list a1 10 permit protocol ip %s/24 %s/24" %(local_subnet,remote_subnet))
        output=self.spsessions[0].execute("show access-list a1")
        str= ' '.join(output.split())
        test_value= re.findall(r'ACL (.+) configuration',str)[0]
        assert_true('a1' in test_value)

        self.step.genStep("Configure tunnel")
        output2=self.spsessions[0].execute("int tunnel t1 create %s %s 1000 4000" %(self.auto1spa_bvi0,self.auto1spb_bvi0))
        self.spsessions[0].execute("int tunnel t1 admin up")
        time.sleep(20)
        output3=self.spsessions[0].execute("show int tunnel t1")
        str3= ' '.join(output3.split())
        test_value3= re.findall(r' Admin: (.+) Oper',str3)[0]
        assert_true('up' in test_value3)

        self.step.genStep("Switch to GRE mode so that we can enable IPSec")
        self.spsessions[0].execute("interface tunnel t1 mode gre")

        self.step.genStep("Enable IPSec for this tunnel")
        self.spsessions[0].execute("interface tunnel t1 ipsec enable")

        self.step.genStep("Configure policy")
        self.spsessions[0].execute("route-map map1 10 match acl a1")
        self.spsessions[0].execute("route-map map1 10 set tunnel t1")
        self.spsessions[0].execute("show route-map map1 10")

        self.step.genStep("Make sure system is not in the bypass")
        self.spsessions[0].execute("system bypass disable")
        time.sleep(5)
        output4=self.spsessions[0].execute("show system")
        str4=' '.join(output4.split())
        test_value4= re.findall(r'Running mode: \* (.+) \*',str4)[0]
        assert_true('Normal' in test_value4)


        self.step.genStep("Configure SP2 with a tunnel,ACL and route-map")
        self.spsessions[1].execute("logging local notice")
        self.step.genStep("Create subnets for the ACL")
        local_subnet = re.sub(r'\.(\d+)$', '.0', self.auto1spb_bvi0)
        remote_subnet = re.sub(r'\.(\d+)$', '.0', self.auto1spa_bvi0)

        self.step.genStep("Configure ACL")
        self.spsessions[1].execute("access-list a1 10 permit protocol ip %s/24 %s/24" % (local_subnet, remote_subnet))
        output5= self.spsessions[1].execute("show access-list a1")
        str5 = ' '.join(output5.split())
        test_value5 = re.findall(r'ACL (.+) configuration', str5)[0]
        assert_true('a1' in test_value5)

        self.step.genStep("Configure tunnel")
        output6= self.spsessions[1].execute("int tunnel t1 create %s %s 1000 4000" % (self.auto1spb_bvi0, self.auto1spa_bvi0))
        self.spsessions[1].execute("int tunnel t1 admin up")
        time.sleep(20)
        output7=self.spsessions[0].execute("show int tunnel t1")
        str7=' '.join(output7.split())
        test_value7= re.findall(r' Admin: (.+) Oper',str7)
        assert_true('up' in test_value7)

        self.step.genStep("Switch to GRE mode so that we can enable IPSec")
        self.spsessions[1].execute("interface tunnel t1 mode gre")

        self.step.genStep("Enable IPSec for this tunnel")
        self.spsessions[1].execute("interface tunnel t1 ipsec enable")

        self.step.genStep("Configure policy")
        self.spsessions[1].execute("route-map map1 10 match acl a1")
        self.spsessions[1].execute("route-map map1 10 set tunnel t1")
        self.spsessions[1].execute("show route-map map1 10")

        self.step.genStep("Make sure system is not in the bypass")
        self.spsessions[1].execute("system bypass disable")
        time.sleep(5)
        output8= self.spsessions[1].execute("show system")
        str8=' '.join(output8.split())
        test_value8= re.findall(r'Running mode: \* (.+) \*', str8)[0]
        assert_true('Normal' in test_value8)

        self.step.genStep("Give the IPSec tunnel time to come up")
        time.sleep(60)
        self.step.genStep("Verify that the system and the tunnel are up")
        self.spsessions[0].execute("show int tunnel t1")
        self.spsessions[1].execute("show int tunnel t1")
        output9=self.spsessions[0].execute("ping %s -c 1 -w 5 -I %s" %(self.auto1spb_bvi0,self.auto1spa_bvi0))
        assert_true('1 packets transmitted, 1 received' in output9)
        output10=self.spsessions[1].execute("ping %s -c 1 -w 5 -I %s" %(self.auto1spa_bvi0,self.auto1spb_bvi0))
        assert_true('1 packets transmitted, 1 received' in output10)
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")

            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
