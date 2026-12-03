import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_Tcpmss_upgrade_from_vxoa817_to_817_verify_tcpmss
]
class TestTcpmssUpgradeFromVxoa817To817VerifyTcpmss(FlowsHelpers, TestCase):
    """
    VXOA-32007:Upgrade from VXOA 8.1.7 to 8.1.7, verify Max TCP MSS.
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B
        self.set_mss1 = "1000"
        self.set_mss2 = "800"
        self.set_default="9000"

    def before(self):
        self.orig_version = getApplianceVersion(self.spsessions[1],'full')
        logging.info('SPB version is: ' + self.orig_version)
        self.test_version = (lab_credentials.get('ip_0330') + '_67550')
        self.final_version = os.environ['VXOA_BRANCH']
        self.tb = GmsTestGlobals.getTestbed().name

        self.step.genInfo("Initializing...")
        if self.orig_version != self.test_version:
            self.step.genStep("Install SPB with version %s using upgrade script." % self.test_version)
            self.installAppliance(self.test_version)
            self.step.genStep("Verify SPB is installed correctly.")
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify SPB is installed correctly.")
        test_version = '.'.join(re.split(r'\.|_', self.test_version)[:3])
        assert_equal(test_version, getApplianceVersion(self.spsessions[1], 'first_3d_str'))

    def installAppliance(self, version):
        self.image_url = "http://mi3/builds/latest/%s/image-%s.img"
        i=1
        image_url = self.image_url % (version, version)
        UpgradeAppliance.upgrade_func(self.spsessions[i], version, image_url)

    def test_Tcpmss_upgrade_from_vxoa817_to_817_verify_tcpmss(self):
        if self.beyond818:
            return
        self.before()
        self.spsessions[0].execute("system max-tcp-mss %s" % self.set_mss1)
        self.step.genInfo('SPA current version is %s, SPB current version is %s,VXOA_BRANCH is %s' % (getApplianceVersion(self.spsessions[0], 'first_3d_str'),getApplianceVersion(self.spsessions[1], 'first_3d_str'), self.final_version))
        final_version = ('0.0.0.0') if os.environ['VXOA_BRANCH'] == 'trunk' else self.final_version
        UpgradeAppliance.main(['', '-t', self.tb, '-b', self.final_version])
        self.step.genInfo("Wait for 10 seconds.")
        time.sleep(10)



    def tearDown(self):
        if self.beyond818:
            return
        try:
            self.step.genStep("Restore changes.")
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
