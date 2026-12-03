import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_zz_teardown_bgp_routemap_enhancements
]
class TestZzTeardownBgpRoutemapEnhancements(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63422: Remove static routes on the Appliance and VRs.
    Remove BGP and OSPF peers and disable BGP, OSPF.
    Remove the route maps and local bgp communities.
    Delete Red segment, overlays and disable segmentation.
    Remove bgp outbound route maps on VR7 and VR4
    author: npadala
    """

    def init(self):
        self.map_type_ss_out = self.drive_data["map_type"][0]
        self.map_type_bgp_in = self.drive_data["map_type"][2]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.default_subsh_out_rtmap = self.drive_data["default_subsh_out_rtmap"][0]
        self.vrs_bgp_out_rtmap = self.drive_data["vrs_bgp_out_rtmap"][0]
        self.vr_names = [self.tb_vrs[0], self.tb_vrs[1], self.tb_vrs[3], self.tb_vrs[4], self.tb_vrs[6], self.tb_vrs[8]]  # using VR1, VR2, VR4, VR5, VR7 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr4 = self.vrs[2]
        self.vr7 = self.vrs[4]

    def test_zzTeardownBgpRoutemapEnhancements(self):
        self.step.genStep('Un-assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.default_seg_subsh_out_rtmap, self.default_segment, self.ecvb['name']))
        self.step.genStep('Un-assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.red_seg_subsh_out_rtmap, self.red_segment, self.ecvb['name']))
        system = applianceGetBySp(RestURL.SYSTEM, self.ecvb)
        default_segment_id = str(self.get_segment_id(self.default_segment))
        red_segment_id = str(self.get_segment_id(self.red_segment))
        system['auto_subnet']['vrf'][default_segment_id]['rtmap_to_subshare'] = self.default_subsh_out_rtmap
        system['auto_subnet']['vrf'][red_segment_id]['rtmap_to_subshare'] = ''
        system['auto_subnet']['vrf'][default_segment_id]['local_communities'] = ''
        system['auto_subnet']['vrf'][red_segment_id]['local_communities'] = ''
        appliancePostBySp(RestURL.SYSTEM, system, self.ecvb)

        self.step.genStep('Delete route maps')
        for sp in self.sps:
            self.deleteRouteMap(sp, map_names=[self.default_seg_bgp_in_rtmap, self.red_seg_bgp_in_rtmap], map_type=self.map_type_bgp_in)
            self.deleteRouteMap(sp, map_names=[self.default_seg_bgp_out_rtmap, self.red_seg_bgp_out_rtmap], map_type=self.map_type_bgp_out)

        self.deleteRouteMap(self.ecvb, map_names=[self.default_seg_subsh_out_rtmap, self.red_seg_subsh_out_rtmap], map_type=self.map_type_ss_out)

        self.step.genStep('Remove static routes on the appliance %s.' % self.ecva['name'])
        self.removeStaticRoutesOnSp(self.ecva, self.default_segment, self.ecva_def_seg_static_prefixes)
        self.removeStaticRoutesOnSp(self.ecva, self.red_segment, self.ecva_red_seg_static_prefixes)

        self.step.genStep('Remove static routes on the appliance %s.' % self.ecvb['name'])
        self.removeStaticRoutesOnSp(self.ecvb, self.default_segment, self.ecvb_def_seg_static_prefixes)
        self.removeStaticRoutesOnSp(self.ecvb, self.red_segment, self.ecvb_red_seg_static_prefixes)

        self.step.genStep('Remove static routes on the VRs')
        self.confStaticRtsInVr(remove=True)

        self.disableBgp(self.ecva, self.default_segment)
        self.disableBgp(self.ecva, self.red_segment)
        self.disableBgp(self.ecvb, self.default_segment)
        self.disableBgp(self.ecvb, self.red_segment)
        self.disableOspf(self.ecvb, self.red_segment)

        for vr in self.vrs:
            removeVRBGPOSPF(vr['vr_sess'], rm_type='bgp')

        self.step.genStep('Delete segments and BIO')
        self.delete_segments()
        self.disable_vrf()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep('Remove bgp out bound route map "%s" on %s' % (self.vrs_bgp_out_rtmap, self.vr7['name']))
        vr_cmds = ['conf t', 'no route-map %s' % self.vrs_bgp_out_rtmap, 'end']
        for cmd in vr_cmds:
            self.vr7['vr_sess'].execute(cmd)

        self.step.genStep('Remove bgp out bound route map "%s" on %s' % (self.vrs_bgp_out_rtmap, self.vr4['name']))
        vr_cmds = ['conf t', 'no route-map %s' % self.vrs_bgp_out_rtmap, 'end']
        for cmd in vr_cmds:
            self.vr4['vr_sess'].execute(cmd)


    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

