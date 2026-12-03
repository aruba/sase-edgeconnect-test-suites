import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.datapath_overlays_teardown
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
        self.tb_name = ApMgmGlobals.getTestbed().testbed['name']
        if self.tb_name == "PVX100systest3":
            self.tgs_name = ['systest3-tgb', 'systest3-tgb']
        else:
            self.tgs_name = ['auto1-tga', 'auto1-tgb']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tga_sess = self.tgs[0]['tgsess']
        self.tgb_sess = self.tgs[1]['tgsess']

    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)
        
    def test_OverlaysTeardown(self):
        sys_mode = getSystemMode(self.spsessions[0])
        if sys_mode == 'router-inline':
            self.step.genStep('Remove configure static route TGA pointing to next hop')
            self.tga_sess.execute("ip route del default")
            self.step.genStep('Restore default route pointing to internet')
            self.tga_sess.execute(("ip route add default via " + lab_credentials.get('ip_2131') + " dev eth0"))
        elif sys_mode == 'bridge':
            self.step.genStep('Configure interface outbound max bandwidth')
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            if_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
            list(map(lambda x: x.execute('system mode bridge bvi0 outbound-max-bw %s' % if_bw), self.spsessions))
        self.step.genStep("Disable 'Automatically include local subnets' option.")
        self.step.genStep("Restore tunnel on appliances.")
        resetTunnel(self.spsessions, self.sps)
        
    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
