import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
from conftest import assert_not_equal
from conftest import assert_false
from conftest import assert_true
import time
pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_routepolicy_passthroughshaped_ilrm,
    pytest.mark.skip()
]
class TestRoutePolicyPassThroughShapedIlrm(ConfigurationCli, TestCase):
    """
    Test functionality using default route policy as  pass through shaped traffic.
     vxoa-3794:Test functionality using default route policy as pass-through shaped traffic on inline-router mode
     Mode: ILRM
    author: skandula
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tga_nh = (lab_credentials.get('ip_1111'))
        self.wanem_eth2 = (lab_credentials.get('ip_1112'))
        # TGs
        self.tgs_name = ['skl2-tga']
        self.tgs = createSpecificTgInfos(self.tgs_name)
        self.wanem_sess = createWanemCliSession(0)

    def test_routepolicy_passthroughshaped_ilrm(self):
        self.step.genStep('Delete existing Route Policies ')
        deleteRoutePolicies(self.spsession)

        self.step.genStep("Configure default route policy with action as pass through unshaped")
        self.spsession.execute("route-map map1 10 match protocol ip any any")
        self.spsession.execute("route-map map1 10 set pass-through shaped")

        self.step.genStep("Enable subnet sharing and advertise tg subnet")
        self.spsession.execute("system auto-subnet enable")
        self.spsession.execute("system auto-subnet add-local-lan enable")
        self.spsession.execute("system auto-subnet add-local-wan enable")

        tg_sn = re.findall(r'.*\.', self.tgs[0]['datapath_ip'])[0] + '0/24'
        tg_dp = re.findall(r'.*\.', self.tgs[0]['datapath_ip'])[0] + '0 /24'
        tg_nh = self.tga_nh
        self.beyond_817 = compareApplianceVersion(self.spsession, '8.1.7')
        if self.beyond_817:
            self.spsession.execute("no subnet %s nexthop %s" % (tg_sn, tg_nh))
            time.sleep(10)
            self.spsession.execute("subnet %s nexthop %s" % (tg_sn, tg_nh))
            self.spsession.execute("subnet %s nexthop %s advertize enable" % (tg_sn, tg_nh))
            self.spsession.execute("subnet %s nexthop %s advertize-routing enable" % (tg_sn, tg_nh))
            self.spsession.execute("subnet %s nexthop %s dir from-wan" % (tg_sn, tg_nh))
        else:
            self.spsession.execute("no subnet %s" % tg_sn)
            time.sleep(10)
            self.spsession.execute("subnet %s advertize enable" % tg_sn)
            self.spsession.execute('ip datapath route %s %s metric 50' % (tg_dp, tg_nh))

        self.step.genStep('Disable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender disable")

        self.step.genStep('Ping from skl2-tga1 to skl2-wanem eth2')
        pingAbort(self.tgs[0])
        ret1 = self.tgs[0]["tgsess"].execute("ping %s -c 10" % self.wanem_eth2)
        time.sleep(10)
        self.step.genInfo(ret1)
        self.step.genInfo("icmp_req: %s" % ret1.count("icmp_req"))
        assert_true(ret1.count("icmp_req") >= 1)

        self.step.genStep('Enable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender enable")

        self.step.genStep('Ping from skl2-tga1 to skl2-wanem eth2')
        pingAbort(self.tgs[0])

        self.wanem_sess.execute("nohup tcpdump -e -i eth1 host %s -B 4096 > /tmp/vxoa-3794.txt &" % self.tgs[0]['datapath_ip'])
        ret2 = self.tgs[0]["tgsess"].execute("ping %s -c 10" % self.wanem_eth2)
        time.sleep(10)
        self.step.genInfo(ret2)
        self.wanem_sess.execute("killall tcpdump")
        ret3 = self.wanem_sess.execute("cat /tmp/vxoa-3794.txt")
        self.step.genInfo(ret3)

        self.step.genStep("Check if 'Always send pass-through traffic to original sender' working as expected")
        self.step.genInfo("ret2.count('icmp_req')=%s" % ret2.count('icmp_req'))
        self.step.genInfo("ret3.count('ICMP echo request')=%s" % ret3.count('ICMP echo request'))
        assert_true(ret2.count("icmp_req") == 0 and ret3.count("ICMP echo request") == 0)

    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            self.step.genStep("Close tga")
            clearAllTgInfos(self.tgs)

            self.step.genStep("Close vxa")
            self.spsession.execute("system passthru-to-sender disable")
            self.spsession.close()

            self.step.genStep("Close wanem")
            self.wanem_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
