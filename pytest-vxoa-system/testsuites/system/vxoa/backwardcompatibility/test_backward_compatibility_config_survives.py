import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dual_bridge,
    pytest.mark.backwardcompatibility,
    pytest.mark.TestBackwardCompatibilityConfigSurvives,
    pytest.mark.skip()
]
class TestBackwardCompatibilityConfigSurvivesl(FlowsHelpers, TestCase):
    """
    vxoa-3063:Ensure configuration survives POST 7.x upgrade
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsessions = [ApplianceSession(ApMgmGlobals.getAppliance())]
        info = getPartitions(self.spsessions[0]) # Get initial version for SP1
        self.init_ver = info[info['last']]
        self.init_par = info['last']
        self.skip_errors = True
        
    def __configure(self):
        self.step.genInfo("Create UDA (User Defined Application) in SP1.")
        printCliError(self.spsessions[0].execute("application 10 app10 protocol ip src-ip any src-port any dst-ip any dst-port any dscp any vlan any"))
        self.step.genInfo("Create traffic classes(5-Datadomain, 6-Snapmirror) in shaper (SP1).")
        printCliError(self.spsessions[0].execute("traffic-class 5 name Datadomain"))
        printCliError(self.spsessions[0].execute("traffic-class 6 name Snapmirror"))
        self.step.genInfo("Create a route Policy using UDA (which was created in step#1) in SP1.")
        printCliError(self.spsessions[0].execute("route-map map1 10 match protocol ip any any app app10 dscp any vlan any"))
        self.step.genInfo("Create QoS policies and use traffic class that were created in step#2 in SP1.")
        printCliError(self.spsessions[0].execute("qos-map map1 10 match protocol ip any any app any dscp any vlan any"))
        printCliError(self.spsessions[0].execute("qos-map map1 10 set traffic-class 5 lan-qos trust-lan wan-qos trust-lan"))
        printCliError(self.spsessions[0].execute("qos-map map1 20 match protocol ip any any app any dscp any vlan any"))
        printCliError(self.spsessions[0].execute("qos-map map1 20 set traffic-class 6 lan-qos trust-lan wan-qos trust-lan"))
        self.step.genInfo("Create an Optimization policy and disable tcp acceleration in SP1.")
        printCliError(self.spsessions[0].execute("opt-map map1 10 match protocol ip any any app any dscp any vlan any"))
        printCliError(self.spsessions[0].execute("opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp disable"))
    
    def __verifyConfigs(self):
        self.step.genInfo("Verify Application app10 exists.")
        ret = self.spsessions[0].execute("show application 10")
        assert_true("app10" in ret, ret)
        self.step.genInfo("Verify shaper traffic classes 5-Datadomain, 6-Snapmirror exist.")
        ret = self.spsessions[0].execute("show shaper configured")
        assert_true("5 Datadomain" in ret, ret)
        assert_true("6 Snapmirror" in ret, ret)
        self.step.genInfo("Verify route policy with application app10 configured exists.")
        ret = self.spsessions[0].execute("show route-map map1 10")
        assert_true("app10" in ret, ret)
        self.step.genInfo("Verify qos policy with traffic class 5 configured exists.")
        ret = self.spsessions[0].execute("show qos-map map1 10")
        assert_true(re.findall(r'Traffic Class:.*(\d)+', ret)[0] == '5', ret)
        self.step.genInfo("Verify qos policy with traffic class 6 configured exists.")
        ret = self.spsessions[0].execute("show qos-map map1 20")
        assert_true(re.findall(r'Traffic Class:.*(\d)+', ret)[0] == '6', ret)
        self.step.genInfo("Verify opt policy with tcp accel disabled(proxy type is none) exists.")
        ret = self.spsessions[0].execute("show opt-map map1 10")
        assert_true(re.findall(r'Proxy Type:\s+(\w+)', ret)[0] == 'none', ret)
        
    def test_BackwardCompatibilityConfigSurvives(self):
        self.step.genStep("Install SP1 with release 6.x.")
        self.upgradeImage((lab_credentials.get('ip_0219') + '_62274'), ('http://mi3/builds/releases/' + lab_credentials.get('ip_0219') + '_62274/image-' + lab_credentials.get('ip_0219') + '_62274.zip'))
        self.step.genStep("Configure settings.")
        self.__configure()
        self.step.genStep("Verify settings are configured properly.")
        self.__verifyConfigs()
        self.step.genStep("Ensure release 7.x shows up in one of the partition and set 'yes' for next boot.")
        self.spsessions[0].execute("boot system %s" % self.init_par)
        self.step.genStep("Save changes.")
        self.spsessions[0].execute("write memory")
        self.step.genStep("Reboot appliance.")
        self.spsessions[0].execute("reboot")
        assert_true(session.waitForAppliancesToReboot(self.spsessions))
        time.sleep(30)
        self.spsessions = [ApplianceSession(ApMgmGlobals.getAppliance())]
        info = getPartitions(self.spsessions[0])
        self.step.genStep("Verify appliance is rebooted and upgraded to 7.x release.")
        assert_equal(info[info['last']], self.init_ver)
        self.step.genStep("Verify configuration is preserved post upgrades from 6.x to 7.x.")
        self.__verifyConfigs()
        
    def tearDown(self):
        try:
            self.upgradeImage(self.init_ver)
            self.spsessions[0].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
