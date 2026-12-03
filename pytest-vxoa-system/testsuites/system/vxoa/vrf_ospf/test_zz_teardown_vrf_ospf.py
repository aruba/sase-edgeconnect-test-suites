import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_zz_teardown_vrf_ospf
]
class TestZzTeardownVrfOspf(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58412: Remove static routes on the Appliance and VRs.
    Remove the route maps.
    Delete Red and Green segments, overlays and disable segmentation.
    author: npadala
    """
    def test_zzTeardownVrfOspf(self):
        self.step.genStep('Un-assign the route map %s from the %s segment on the appliance %s.' % (self.red_seg_subsh_rtmap, self.red_segment, self.app_b['name']))
        system = applianceGetBySp(RestURL.SYSTEM, self.app_b)
        system['auto_subnet']['vrf'][str(self.get_segment_id(self.red_segment))]['rtmap_to_subshare'] = ''
        appliancePostBySp(RestURL.SYSTEM, system, self.app_b)

        self.step.genStep('Delete route maps')
        self.deleteRouteMap(self.app_b, map_names=[self.red_seg_subsh_rtmap], map_type='subshare-out')
        self.deleteRouteMap(self.app_b, map_names=[self.red_seg_ospf_rtmap], map_type='ospf-out')
        self.deleteRouteMap(self.app_a, map_names=[self.red_seg_ospf_rtmap], map_type='ospf-out')

        self.step.genStep('Remove static routes on the appliance %s.' % self.app_b['name'])
        self.removeStaticRoutesOnSp(self.app_b, self.default_segment, self.app_b_default_seg_static_rts)
        self.removeStaticRoutesOnSp(self.app_b, self.red_segment, self.app_b_red_seg_static_rts)
        self.removeStaticRoutesOnSp(self.app_b, self.green_segment, self.app_b_green_seg_static_rts)

        self.step.genStep('Remove static routes on the VRs')
        self.confStaticRtsInVr(remove=True)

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

