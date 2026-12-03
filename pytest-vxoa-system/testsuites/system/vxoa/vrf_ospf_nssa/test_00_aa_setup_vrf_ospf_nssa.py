import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_00_aa_setup_vrf_ospf_nssa
]
class TestAaSetupVrfOspfNssa(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58862: Enable segmentation, add Red segment, assign segments to lan interfaces and assign labels to wan interfaces.
    Create overlay and apply overlay.
    Allow ospf in default sub share route map in the appliance B.
    Allow local/static in ospf route map in the appliance B.
    Add loopbacks in VRs and static routes in Appliance B.
    author: npadala
    """
    def init(self):
        self.BIO = self.drive_data["BIO"][0]
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[4], self.tb_vrs[5], self.tb_vrs[6], self.tb_vrs[7], self.tb_vrs[8], self.tb_vrs[9]]  # using VR4,VR7, VR8, VR5, VR6, VR9 and VR10
        self.vrs = createSpecificVRInfo(self.vr_names)

    def test_00_AaSetupVrfOspfNssa(self):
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

        self.step.genStep('Allow ospf on the route map %s on the appliance %s.' % (self.default_seg_subsh_rtmap, self.app_b['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.app_b)
        rt_maps[self.default_seg_subsh_rtmap]['prio']['65525']['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.app_b)

        self.step.genStep('Allow local/static and BGP on the ospf route map %s on the appliance %s.' % (self.default_seg_ospf_rtmap, self.app_b['name']))
        ospf_rtmaps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, self.app_b)
        ospf_rtmaps[self.default_seg_ospf_rtmap]['prio']['65505']['set']['action'] = "permit"
        ospf_rtmaps[self.default_seg_ospf_rtmap]['prio']['65535']['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, ospf_rtmaps, self.app_b)

        self.step.genStep('Add static routes on the appliance %s.' % self.app_b['name'])
        self.addStaticRoutesOnSp(self.app_b, self.default_segment, self.app_b_default_seg_static_rts)
        self.addStaticRoutesOnSp(self.app_b, self.red_segment, self.app_b_red_seg_static_rts)

        self.step.genStep('Configure loopbacks and add IPs on VRs.')
        vr_num = 4
        for vr in self.vrs:
            vr_lo_ips = self.drive_data['vr' + str(vr_num) + '_lo_ip']
            self.createLoopbackAndAddIPsInVR(vr, self.loopbacks, [[vr_lo_ips[0]], [vr_lo_ips[1]], [vr_lo_ips[2]]])
            vr_num += 1

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

