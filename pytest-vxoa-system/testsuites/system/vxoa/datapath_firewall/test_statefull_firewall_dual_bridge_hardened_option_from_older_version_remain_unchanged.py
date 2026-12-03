import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_bridge_ilrm,
    pytest.mark.datapath_sfw_dual_bridge_harden_option_from_older_version_remain_unchanged
]
class TestStatefulFirewallDualBridgeHardenOptionFromOlderVersionRemainUnchanged(SystemVxoaStatefullFirewallBridgeIlrmTemp, TestCase):
    """
    VXOA-31956: Dual Bridge, enable the Hardening option on older version and check that it should remain unchanged when upgraded
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.image_url = self.drive_data['image_url'][0]
        self.sps = [ApMgmGlobals.getApplianceByIndex('A')]
        self.spsessions = [ApplianceSession(self.sps[0])]
        self.branch = getApplianceVersion(self.spsessions[0], ret='first_3d_str')
        self.cur_version = ApMgmGlobals.getApVer()
        self.spApplianceMode='dualBridge'

    def test_StatefullFirewallDualBridgeHardenOptionFromOlderVersionRemainUnchanged(self):
        self.step.genStep("Downgrade the appliance to an older version.")
        older_ver = self.getOlderImageVersion(self.branch)
        self.installImage(self.spsessions[0], older_ver)
        
        self.step.genStep("Verify vxoa %s is installed." % older_ver)
        self.spsessions[0].close()
        self.spsessions = [ApplianceSession(self.sps[0])]
        assert_equal(older_ver, getApplianceVersion(self.spsessions[0], ret='full'))
        
        self.step.genStep("Enable Harden option.")
        self.setWanFirewall(1)
        self.spsessions[0].execute("write memory")
        
        self.step.genStep("Upgrade appliance to vxoa %s." % self.cur_version)
        self.installImage(self.spsessions[0], self.cur_version, fresh_install=False)
        
        self.step.genStep("Verify vxoa %s is installed." % self.cur_version)
        self.spsessions[0].close()
        self.spsessions = [ApplianceSession(self.sps[0])]
        assert_equal(self.cur_version, getApplianceVersion(self.spsessions[0], ret='full'))
        
        self.step.genStep("Verify harden option remains unchanged.")
        assert_equal(1, int(self.getFwMode(0, 'bvi0')))
        assert_equal(1, int(self.getFwMode(0, 'bvi1')))
    
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.installImage(self.spsessions[0], self.cur_version)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsessions[0].close()
