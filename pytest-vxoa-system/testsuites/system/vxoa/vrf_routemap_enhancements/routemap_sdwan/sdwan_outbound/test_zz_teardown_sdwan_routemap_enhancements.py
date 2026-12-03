import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_sdwan,
    pytest.mark.test_zz_teardown_sdwan_routemap_enhancements
]
class TestZzTeardownSdwanRoutemapEnhancements(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63467: Remove static routes on the Appliance and VRs.
    Remove BGP and OSPF peers and disable BGP, OSPF.
    Remove the route maps.
    Delete Red segment, overlays and disable segmentation.

    author: npadala
    Feature: OSPF, BGP, SDWAN, SD-WAN, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.map_type_subsh_out = self.drive_data["map_type"][0]
        self.default_subsh_out_rtmap = self.drive_data["default_subsh_out_rtmap"][0]
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[8]]  # using VR4 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)

    def test_zzTeardownSdwanRoutemapEnhancements(self):
        self.step.genStep('Un-assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.default_seg_subsh_out_rtmap, self.default_segment, self.ecvb['name']))
        self.step.genStep('Un-assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.red_seg_subsh_out_rtmap, self.red_segment, self.ecvb['name']))
        system = applianceGetBySp(RestURL.SYSTEM, self.ecvb)
        default_segment_id = str(self.get_segment_id(self.default_segment))
        red_segment_id = str(self.get_segment_id(self.red_segment))
        system['auto_subnet']['vrf'][default_segment_id]['rtmap_to_subshare'] = self.default_subsh_out_rtmap
        system['auto_subnet']['vrf'][red_segment_id]['rtmap_to_subshare'] = ''
        appliancePostBySp(RestURL.SYSTEM, system, self.ecvb)

        self.step.genStep('Delete route maps')
        self.deleteRouteMap(self.ecvb, map_names=[self.default_seg_subsh_out_rtmap, self.red_seg_subsh_out_rtmap], map_type=self.map_type_subsh_out)

        self.step.genStep('Remove static routes on the appliance %s.' % self.ecvb['name'])
        self.removeStaticRoutesOnSp(self.ecvb, self.default_segment, self.ecvb_def_seg_static_prefixes)
        self.removeStaticRoutesOnSp(self.ecvb, self.red_segment, self.ecvb_red_seg_static_prefixes)

        self.step.genStep('Remove static routes on the VRs')
        self.confStaticRtsInVr(remove=True)

        self.disableOspf(self.ecvb, self.default_segment)
        self.disableBgp(self.ecvb, self.red_segment)

        for vr in self.vrs:
            removeVRBGPOSPF(vr['vr_sess'])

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
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

