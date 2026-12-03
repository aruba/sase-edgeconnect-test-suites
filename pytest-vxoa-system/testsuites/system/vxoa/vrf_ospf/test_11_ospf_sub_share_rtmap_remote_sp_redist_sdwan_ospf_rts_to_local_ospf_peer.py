import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_11_ospf_sub_share_rtmap_remote_sp_redist_sdwan_ospf_rts_to_local_ospf_peer
]
class TestOspfSubShareRtmapRemoteSpRedistSdwanOspfRtsToLocalOspfPeer(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58405: Have appliance B learns OSPF routes with TAG:114 in "default", and TAG:1414 in "non-default"; verify routes gets install appropriately in each segment; ensure they're subshare to remote peer
    appliance A appropriately in each segment; ensure remote appliance redistributes these routes to its local OSPF peer(s) with appropriate TAGs.
    Now go to App B, and in sub-share route-map of "non-default" segment set the OSPF TAG to 1515 for source protocol OSPF; verify App B advertises OSPF routes in "non-default" segment
    with TAG:1515 (not 1414) to remote App B and ensure App A advertise sd-wan OSPF routes with tag 1515 to it's local OSPF peer.
    Test bed: SQA_Auto_VRF6
    App a: wan2 - Default, lan1 - Red.
    App b: lan1- Default, lan2- Red.
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[0], self.tb_vrs[1], self.tb_vrs[3], self.tb_vrs[4]]  # using VR1, VR2, VR4 and VR5
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.app_b_default_seg_vr_static_rts = self.vr4_static_rts
        self.app_b_red_seg_vr_static_rts = self.vr5_static_rts
        self.app_a_red_seg_vr1 = self.vrs[0]
        self.app_a_def_seg_vr2 = self.vrs[1]
        self.app_b_def_seg_vr4 = self.vrs[2]
        self.app_b_red_seg_vr5 = self.vrs[3]
        self.def_seg_tag = '114'
        self.red_seg_tag = '1414'
        self.org_maps_subsh = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.app_b)
        self.segments = self.segments[:-1]  # using only Default and Red segments in this test case
        self.ospf_on_vr = {
                            '0': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[0],  # VR1
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecva_lan_nw_ids[1], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            },
                            '1': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[1],  # VR2
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecva_wan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            },
                            '2': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[3],  # VR4
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[1], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            },
                            '3': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[4],  # VR5
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[2], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            }
                        }

    def test_11_OspfSubShareRtmapRemoteSpRedistSdwanOspfRtsToLocalOspfPeer(self):
        self.configOspfOnVR()

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)
            self.deleteOspfInterface(self.app_a, segment)
            self.deleteAreas(self.app_a, segment)

        self.configOspf(self.app_b, segment=self.default_segment)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[4], segment=self.default_segment)  # VR4

        self.configOspf(self.app_b, segment=self.red_segment)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # VR5

        self.configOspf(self.app_a, segment=self.default_segment)
        self.addArea(self.app_a, segment=self.default_segment)
        self.addOspfInterface(self.app_a, self.ecva_intfs[2], segment=self.default_segment)  # VR2

        self.configOspf(self.app_a, segment=self.red_segment)
        self.addArea(self.app_a, segment=self.red_segment)
        self.addOspfInterface(self.app_a, self.ecva_intfs[4], segment=self.red_segment)  # VR1

        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[3]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4]]))
        time.sleep(30)

        self.step.genStep('Verify that the appliance %s is redistributed the ospf routes to the peer appliance %s on the %s segment with the ospf tag %s.'
                          % (self.app_b['name'], self.app_a['name'], self.default_segment, self.def_seg_tag))
        self.__verifyOspfTagOnRemoteSpInDefaultSegment()

        self.step.genStep('Verify that the appliance %s is redistributed the ospf routes to the peer appliance %s on the %s segment with the ospf tag %s.'
                          % (self.app_b['name'], self.app_a['name'], self.red_segment, self.red_seg_tag))
        self.__verifyOspfTagOnRemoteSpInRedSegment()

        self.step.genStep('Verify remote appliance "%s" redistributes ospf routes to its local OSPF peer(s) with the tag %s on the %s segment.'
                          % (self.app_a['name'], self.def_seg_tag, self.default_segment))
        self.__verifyOspfTagOnRemoteSpOspfPeerInDefaultSegment()

        self.step.genStep('Verify remote appliance "%s" redistributes ospf routes to its local OSPF peer(s) with the tag %s on the %s segment.'
                          % (self.app_a['name'], self.red_seg_tag, self.red_segment))
        self.__verifyOspfTagOnRemoteSpOspfPeerInRedSegment()

        self.red_seg_tag = '1515'
        self.step.genStep('In sub-share route-map of %s segment set the OSPF TAG to %s for source protocol OSPF on the appliance %s.' % (self.red_segment, self.red_seg_tag, self.app_b['name']))
        subsh_rtmap = copy.deepcopy(self.org_maps_subsh)
        subsh_rtmap[self.red_seg_subsh_rtmap]['prio']['20']['set']['ospf_tag'] = self.red_seg_tag
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, subsh_rtmap, self.app_b)
        time.sleep(30)

        self.step.genStep('Verify that the appliance %s is redistributed the ospf routes to the peer appliance %s on the %s segment with the changed ospf tag %s.'
                          % (self.app_b['name'], self.app_a['name'], self.red_segment, self.red_seg_tag))
        self.__verifyOspfTagOnRemoteSpInRedSegment()

        self.step.genStep('Verify that there is no change in the tag of redistributed ospf routes from the appliance %s to the appliance %s on the segment %s'
                          % (self.app_b['name'], self.app_a['name'], self.default_segment))
        self.__verifyOspfTagOnRemoteSpInDefaultSegment()

        self.step.genStep('Verify remote appliance "%s" redistributes ospf routes to its local OSPF peer(s) with the changed tag %s on the %s segment.'
                          % (self.app_a['name'], self.red_seg_tag, self.red_segment))
        self.__verifyOspfTagOnRemoteSpOspfPeerInRedSegment()

        self.step.genStep('Verify that there is no change in the tag of redistributes ospf routes from the appliance %s to its local OSPF peer(s) on the %s segment.'
                          % (self.app_a['name'], self.default_segment))
        self.__verifyOspfTagOnRemoteSpOspfPeerInDefaultSegment()

    def __verifyOspfTagOnRemoteSpInDefaultSegment(self):
        app_a_def_seg_ospf_rts = self.getSpOspfRoutes(self.app_a, self.default_segment, full_details=True)
        app_a_def_seg_ospf_rts_with_exp_tag = [x for x in app_a_def_seg_ospf_rts if x['subnet'] in self.app_b_default_seg_vr_static_rts and x['tag'] == self.def_seg_tag]
        assert_equal(len(app_a_def_seg_ospf_rts_with_exp_tag), len(self.app_b_default_seg_vr_static_rts), 'Tag %s is not correct for the SD-Wan ospf routes in %s segment in the appliance %s.'
                     % (self.def_seg_tag, self.default_segment, self.app_a['name']))

    def __verifyOspfTagOnRemoteSpInRedSegment(self):
        app_a_red_seg_ospf_rts = self.getSpOspfRoutes(self.app_a, self.red_segment, full_details=True)
        app_a_red_seg_ospf_rts_with_exp_tag = [x for x in app_a_red_seg_ospf_rts if x['subnet'] in self.app_b_red_seg_vr_static_rts and x['tag'] == self.red_seg_tag]
        assert_equal(len(app_a_red_seg_ospf_rts_with_exp_tag), len(self.app_b_red_seg_vr_static_rts),
                     'Tag %s is not correct for the SD-Wan ospf routes in %s segment in the appliance %s.' % (self.red_seg_tag, self.red_segment, self.app_a['name']))

    def __verifyOspfTagOnRemoteSpOspfPeerInDefaultSegment(self):
        ospf_routes_in_vr = self.getVrOspfRoutes(self.app_a_def_seg_vr2['vr_sess'], full_details=True)
        app_b_def_seg_vr_static_rts = [x.split('/')[0] for x in self.app_b_default_seg_vr_static_rts]
        app_a_def_seg_vr_ospf_rts_with_exp_tag = [x for x in ospf_routes_in_vr if x['prefix'] in app_b_def_seg_vr_static_rts and x['tag'] == self.def_seg_tag]
        assert_equal(len(app_a_def_seg_vr_ospf_rts_with_exp_tag), len(app_b_def_seg_vr_static_rts),
                     'Tag is not as as expected for the SD-Wan OSPF routes in the appliance %s ospf peer vr "%s" on the segment %s.' % (self.app_a['name'], self.app_a_def_seg_vr2['name'], self.default_segment))

    def __verifyOspfTagOnRemoteSpOspfPeerInRedSegment(self):
        ospf_routes_in_vr = self.getVrOspfRoutes(self.app_a_red_seg_vr1['vr_sess'], full_details=True)
        app_b_red_seg_vr_static_rts = [x.split('/')[0] for x in self.app_b_red_seg_vr_static_rts]
        app_a_red_seg_vr_ospf_rts_with_exp_tag = [x for x in ospf_routes_in_vr if x['prefix'] in app_b_red_seg_vr_static_rts and x['tag'] == self.red_seg_tag]
        assert_equal(len(app_a_red_seg_vr_ospf_rts_with_exp_tag), len(app_b_red_seg_vr_static_rts), 'Tag is not as as expected for the SD-Wan OSPF routes in the appliance %s ospf peer vr "%s" on the segment %s'
                     % (self.app_a['name'], self.app_a_red_seg_vr1['name'], self.red_segment))

    def tearDown(self):
        try:
            appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.org_maps_subsh, self.app_b)
            self.removeOspfOnVRs()
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
                self.disableOspf(self.app_a, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

