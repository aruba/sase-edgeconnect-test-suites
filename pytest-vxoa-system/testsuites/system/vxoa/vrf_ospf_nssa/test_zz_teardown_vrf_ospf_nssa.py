import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_zz_teardown_vrf_ospf_nssa
]
class TestZzTeardownVrfOspfNssa(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58869: Remove loopbacks on the Appliance and VRs.
    Delete Red segment, overlays and disable segmentation.
    author: npadala
    """
    def init(self):
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[4], self.tb_vrs[5], self.tb_vrs[6], self.tb_vrs[7], self.tb_vrs[8], self.tb_vrs[9]]  # using VR4,VR7, VR8, VR5, VR6, VR9 and VR10
        self.vrs = createSpecificVRInfo(self.vr_names)

    def test_zzTeardownVrfOspfNssa(self):
        self.step.genStep('Remove static routes on the appliance %s.' % self.app_b['name'])
        self.removeStaticRoutesOnSp(self.app_b, self.default_segment, self.app_b_default_seg_static_rts)
        self.removeStaticRoutesOnSp(self.app_b, self.red_segment, self.app_b_red_seg_static_rts)

        for vr in self.vrs:
            self.deleteLoopbacksInVR(vr, self.loopbacks)

        self.step.genStep('Delete segments and BIO')
        self.delete_segments()
        self.disable_vrf()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

