import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_00_aa_setup_vrf_ospf
]
class TestAaSetupVrfOspf(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58394: Enable segmentation, add Red and Green segments, assign segments to lan interfaces and assign labels to wan interfaces.
    Create overlay and apply overlay.
    Create ospf out and sub share out route maps.
    Allow ospf in default sub share route map in the appliance B.
    Allow local/static in ospf route map in the appliance B.
    Add static routes in VRs and Appliance B.
    author: npadala
    """
    def init(self):
        self.BIO = self.drive_data["BIO"][0]

    def test_00_AaSetupVrfOspf(self):
        self.add_segments(self.all_segments[1:])
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segment")

        labels_data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0}, "2": {"name": "INET1", "active": True, "topology": 0}, "3": {"name": "LTE", "active": True, "topology": 2},
                               "6": {"name": "INET2", "active": True, "topology": 0}, "7": {"name": "MPLS2", "active": True, "topology": 0}},
                       "lan": {"4": {"name": "Voice", "active": True, "topology": 0}, "5": {"name": "Data", "active": True, "topology": 0}}}
        self.removeBIO()
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels_data)
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.app_a, interfaces=self.drive_data['ecva_interfaces'], labels=self.drive_data['ecva_labels'], vrfs=self.drive_data['ecva_vrfs'])
        self.update_deployment_profile_vrf(self.app_b, interfaces=self.drive_data['ecvb_interfaces'], labels=self.drive_data['ecvb_labels'], vrfs=self.drive_data['ecvb_vrfs'])

        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO, sps=[self.app_a, self.app_b])

        self.sp_a = OSPF_SP_lib(self.app_a_session, self.sps)
        self.sp_b = OSPF_SP_lib(self.app_b_session, self.sps)

        self.step.genStep('Create ospf out route map %s on the appliance %s.' % (self.red_seg_ospf_rtmap, self.app_a['name']))
        self.sp_a.createRoutemapOSPF(self.app_a, self.red_seg_ospf_rtmap, map_type="ospf-out")
        self.sp_a.addRoutemap(self.app_a, self.red_seg_ospf_rtmap, map_type="ospf-out", prio="10", src_proto="subshare")

        self.step.genStep('Create ospf out route map %s on the appliance %s.' % (self.red_seg_ospf_rtmap, self.app_b['name']))
        self.sp_b.createRoutemapOSPF(self.app_b, self.red_seg_ospf_rtmap, map_type="ospf-out")
        self.sp_b.addRoutemap(self.app_b, self.red_seg_ospf_rtmap, map_type="ospf-out", prio="10", src_proto="local")

        self.step.genStep('Create sub share out route map %s on the appliance %s.' % (self.red_seg_subsh_rtmap, self.app_b['name']))
        self.sp_b.createRoutemapSub(self.app_b, self.red_seg_subsh_rtmap)

        self.step.genStep('Assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.red_seg_subsh_rtmap, self.red_segment, self.app_b['name']))
        system = applianceGetBySp(RestURL.SYSTEM, self.app_b)
        red_segment_id = str(self.get_segment_id(self.red_segment))
        system['auto_subnet']['vrf'][red_segment_id]['rtmap_to_subshare'] = self.red_seg_subsh_rtmap
        appliancePostBySp(RestURL.SYSTEM, system, self.app_b)

        self.step.genStep('Allow ospf on the route map %s on the appliance %s.' % (self.default_seg_subsh_rtmap, self.app_b['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.app_b)
        rt_maps[self.default_seg_subsh_rtmap]['prio']['65525']['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.app_b)

        self.step.genStep('Allow local/static on the ospf route map %s on the appliance %s.' % (self.default_seg_ospf_rtmap, self.app_b['name']))
        ospf_rtmaps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, self.app_b)
        ospf_rtmaps[self.default_seg_ospf_rtmap]['prio']['65505']['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, ospf_rtmaps, self.app_b)

        self.step.genStep('Add static routes on the appliance %s.' % self.app_b['name'])
        self.addStaticRoutesOnSp(self.app_b, self.default_segment, self.app_b_default_seg_static_rts)
        self.addStaticRoutesOnSp(self.app_b, self.red_segment, self.app_b_red_seg_static_rts)
        self.addStaticRoutesOnSp(self.app_b, self.green_segment, self.app_b_green_seg_static_rts)

        self.step.genStep('Configure static routes on VRs.')
        self.confStaticRtsInVr()

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

