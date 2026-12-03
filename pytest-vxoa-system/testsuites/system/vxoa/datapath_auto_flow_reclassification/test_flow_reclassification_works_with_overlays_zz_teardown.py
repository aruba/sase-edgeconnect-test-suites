import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_overlay_zz_cleanup
]
class TestOverlaysTeardown(TestCase):
    """
    Configure dual bridge mode and interface labels for overlays
    author: yye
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
        self.step.genStep("Restore tunnel on appliances.")
        resetTunnel(self.spsessions, self.sps)
        
    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
