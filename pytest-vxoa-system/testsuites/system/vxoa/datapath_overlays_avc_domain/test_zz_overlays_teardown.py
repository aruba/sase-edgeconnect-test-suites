import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc_domain,
    pytest.mark.datapath_overlays_avc_domain_teardown
]
class TestOverlaysTeardown(TestCase):
    """
    Configure dual bridge mode and interface labels for overlays
    author: jli
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond8193 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0358')))

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)
        
    def test_OverlaysTeardown(self):
        if self.beyond8193:
            self.__enforceOverlay('true')

        sys_mode = getSystemMode(self.spsessions[0])
        if sys_mode == 'router-inline':
            pass
        elif sys_mode == 'bridge':
            self.step.genStep('Configure interface outbound max bandwidth')
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            if_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
            list(map(lambda x: x.execute('system mode bridge bvi0 outbound-max-bw %s' % if_bw), self.spsessions))
        self.step.genStep("Disable 'Automatically include local subnets' option.")
        self.__enableLocalSubnets('disable')
        self.step.genStep("Restore tunnel on appliances.")
        resetTunnel(self.spsessions, self.sps)

    def __enforceOverlay(self, status='true'):
        self.step.genStep("Enforce overlay(maintain end-to-end mapping): %s" % status)
        enforce_overlay = {"enforce_overlay": '%s' % status}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, enforce_overlay, x), self.indexes))
        
    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
