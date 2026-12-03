import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.datapath_overlays_avc_teardown
]
class TestOverlaysTeardown(TestCase):
    """
    Configure dual bridge mode and interface labels for overlays
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        
    def test_OverlaysTeardown(self):
        sys_mode = getSystemMode(self.spsessions[0])
        if sys_mode == 'router-inline':
            pass
        elif sys_mode == 'bridge':
            self.step.genStep('Configure interface outbound max bandwidth')
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            if_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
            list(map(lambda x: x.execute('system mode bridge bvi0 outbound-max-bw %s' % if_bw), self.spsessions))
        self.step.genStep("Disable 'Automatically include local subnets' option.")
        # self.__enableLocalSubnets('disable')
        self.step.genStep("Restore tunnel on appliances.")
        resetTunnel(self.spsessions, self.sps)

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)
        
    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
