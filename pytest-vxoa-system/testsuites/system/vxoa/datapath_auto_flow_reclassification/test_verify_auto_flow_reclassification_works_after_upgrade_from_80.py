import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_verify_auto_flow_reclassification_works_after_upgrade_from_80,
    pytest.mark.skip()
]
class TestVerifyAutoFlowReclassificationWorksAfterUpgradeFrom80(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27712: Upgrade from 8.0 and verify flow re-classification works
    author: yye
    """
    # Overload the 'init' method to initialize variable
    def init(self):
        self.orig_version = getApplianceVersion(self.spsessions[0])
        self.test_version = (lab_credentials.get('ip_0285') + '_65705')
        self.final_version = os.environ['VXOA_BRANCH']
        logging.info('Appliance version is: %s' % self.orig_version)
        self.tb = GmsTestGlobals.getTestbed().name

    def before(self):
        self.step.genInfo("Initializing...")
        if self.orig_version != self.test_version :
            self.step.genStep("Install appliance with version %s using upgrade script." % self.test_version)
            #UpgradeAppliance.main(['', '-t', self.tb, '-b', self.test_version])
            self.installAppliance(self.test_version)
            #self.step.genInfo("Wait for 180 seconds.")
            #time.sleep(180)
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify appliance is installed correctly.")
        for i,sess in enumerate(self.spsessions):
            test_version='.'.join(re.split(r'\.|_',self.test_version)[:3])
            assert_equal(test_version, getApplianceVersion(sess,'first_3d_str'))

        self.step.genStep("Upgrade appliance with the latest version %s using upgrade script." % self.final_version)
        if self.test_version !=  self.final_version:
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.final_version])
            self.step.genInfo("Wait for 180 seconds.")
            time.sleep(180)
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify appliance is upgraded to version %s." % self.final_version)
        final_version = ('0.0.0.0') if os.environ['VXOA_BRANCH'] == 'trunk' else self.final_version
        for i,sess in enumerate(self.spsessions):
            assert_true(final_version.startswith(getApplianceVersion(sess)))

    def test_VerifyAutoFlowReclassificationWorksAfterUpgradeFrom80(self):
        """
        1. Fresh install appliances with version 8.0 using upgrade script
        2. Verify appliance is upgraded to 8.0
        2. Upgrade appliance to the VXOA_BRANCH version using upgrade script
        4. Verify appliance is upgraded to VXOA_BRANCH version
        6. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        7. Add a new Route Policy,set the destination to 'pass-through'.
        8. Generate Traffic
        9. Check the original tunnel is 'pass-through'.
        10. Update the route policy,set the destination to 'drop'.
        11. Verify the tunnel after Flows Reclassification is 'Policy drop' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def installAppliance(self, version):
        self.image_url ="http://mi3/builds/latest/%s/image-%s.img"
        for i in [0, 1]:
            image_url = self.image_url %(version, version)
            UpgradeAppliance.upgrade_func(self.spsessions[i], version, image_url)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            deleteRoutePolicies(self.spsessions[0])
            final_version = ('0.0.0.0') if os.environ['VXOA_BRANCH'] == 'trunk' else self.final_version
            if final_version.startswith(getApplianceVersion(self.spsessions[0])) == False or final_version.startswith(getApplianceVersion(self.spsessions[1])) == False:
                UpgradeAppliance.main(['', '-t', self.tb, '-b', self.final_version])
                self.step.genInfo("Wait for 180 seconds.")
                time.sleep(180)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass