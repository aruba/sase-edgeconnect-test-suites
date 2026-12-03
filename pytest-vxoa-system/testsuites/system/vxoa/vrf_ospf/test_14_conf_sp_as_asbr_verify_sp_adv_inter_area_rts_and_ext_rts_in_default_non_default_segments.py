import pytest
import time

from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_vrf,
    pytest.mark.test_14_conf_sp_as_asbr_verify_sp_adv_inter_area_rts_and_ext_rts_in_default_non_default_segments
]
class TestConfSpAsAsbrVerifySpAdvInterAreaRtsAndExtRtsInDefaultNonDefaultSegments(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58408: Configure appliance as ASBR; Verify appliance advertises IR (Inter-area Routes, External routes) to peers across areas..
    (Note: We don't support virtual links; so appliance can only be ABR/ASBR, if the appliance in given area is directly connected to backbone area 0)
    Test bed: SQA_Auto_VRF6
    Default segment on wan2 and lan1: Config BGP b/w VR4 and the appliance B. Area 0 between Appliance B and VR7, Area 2 between VR7 and VR8.
    Red segment on lan2 and lan3: Config BGP b/w VR9 and the appliance B. Area 0 between Appliance B and VR5, Area 2 between VR5 and VR6.
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[6], self.tb_vrs[7], self.tb_vrs[8], self.tb_vrs[4], self.tb_vrs[5]]  # using VR4, VR7, VR8, VR9, VR5 and VR6
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.bgp_vrs = [self.vrs[0], self.vrs[3]]
        self.ospf_vrs = [self.vrs[1], self.vrs[2], self.vrs[4], self.vrs[5]]
        self.exp_def_seg_e1_routes = [x.split('/')[0] for x in self.vr4_static_rts]
        self.exp_red_seg_e1_routes = [x.split('/')[0] for x in self.vr9_static_rts]
        self.exp_def_seg_ia_routes = [self.ecvb_wan_nw_ids[2]]
        self.exp_def_seg_e2_routes = [x.split('/')[0] for x in self.app_b_default_seg_static_rts]
        self.exp_red_seg_e2_routes = [x.split('/')[0] for x in self.app_b_red_seg_static_rts]
        self.exp_red_seg_ia_routes = [self.ecvb_lan_nw_ids[2]]
        self.def_seg_vr4 = self.vrs[0]
        self.def_seg_vr7 = self.vrs[1]
        self.def_seg_vr8 = self.vrs[2]
        self.red_seg_vr9 = self.vrs[3]
        self.red_seg_vr5 = self.vrs[4]
        self.red_seg_vr6 = self.vrs[5]
        self.vr_areas = [0, 2]
        self.vr6_nw_id = '.'.join(self.vr_g1_ips[5].split('.')[:-1] + ['0'])
        self.vr8_nw_id = '.'.join(self.vr_g1_ips[7].split('.')[:-1] + ['0'])
        self.bgp_asn = 100
        self.nbr_asn = 100
        self.segments = self.segments[:-1]  # using only Default and Red segments in this test case
        self.exp_e1_e2_ia_rts_in_vrs_def_segment = [[self.def_seg_vr7, {'E1': self.exp_def_seg_e1_routes, 'E2': self.exp_def_seg_e2_routes}],
                                                    [self.def_seg_vr8, {'E1': self.exp_def_seg_e1_routes, 'E2': self.exp_def_seg_e2_routes, 'IA': self.exp_def_seg_ia_routes}]]
        self.exp_e1_e2_ia_rts_in_vrs_red_segment = [[self.red_seg_vr5, {'E1': self.exp_red_seg_e1_routes, 'E2': self.exp_red_seg_e2_routes}],
                                                    [self.red_seg_vr6, {'E1': self.exp_red_seg_e1_routes, 'E2': self.exp_red_seg_e2_routes, 'IA': self.exp_red_seg_ia_routes}]]
        self.org_maps_ospf_out = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, self.app_b)
        self.rtr_id_def_seg = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.rtr_id_red_seg = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.ospf_on_vr = {
                            '1': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[6],  # VR7
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_wan_nw_ids[2], self.ospf_wildcard_mask, self.vr_areas[0]],
                                    [self.vr8_nw_id, self.ospf_wildcard_mask, self.vr_areas[1]]
                                ]
                            },
                            '2': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[7],  # VR8
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.vr8_nw_id, self.ospf_wildcard_mask, self.vr_areas[1]]
                                ]
                            },
                            '4': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[4],  # VR5
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[2], self.ospf_wildcard_mask, self.vr_areas[0]],
                                    [self.vr6_nw_id, self.ospf_wildcard_mask, self.vr_areas[1]]
                                ]
                            },
                            '5': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[5],  # VR6
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.vr6_nw_id, self.ospf_wildcard_mask, self.vr_areas[1]]
                                ]
                            }
                          }

    def test_14_ConfSpAsAsbrVerifySpAdvInterAreaRtsAndExtRtsInDefaultNonDefaultSegments(self):
        self.configOspfOnVR()
        self.configBgpOnVR(self.def_seg_vr4, self.ecvb_lan_ips[1])
        self.configBgpOnVR(self.red_seg_vr9, self.ecvb_lan_ips[3])

        self.step.genStep('Change OSPF Metric Type as E1 on the ospf route map %s and use this rtmap for both default and non default segments' % self.default_seg_ospf_rtmap)
        ospf_rtmap = copy.deepcopy(self.org_maps_ospf_out)
        ospf_rtmap[self.default_seg_ospf_rtmap]['prio']['65535']['set']['action'] = "permit"
        ospf_rtmap[self.default_seg_ospf_rtmap]['prio']['65535']['set']['ospf_rtype'] = "1"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, ospf_rtmap, self.app_b)

        for segment in self.segments:
            self.deleteOspfInterface(self.app_b, segment)
            self.deleteAreas(self.app_b, segment)
            self.deleteBgpPeers(self.app_b, segment)

        self.configBgp(self.app_b, segment=self.default_segment, asn=self.bgp_asn, rtr_id=self.rtr_id_def_seg)
        self.addBgpPeer(self.app_b, segment=self.default_segment, peer_ip=self.vr_g1_ips[3], peer_asn=self.nbr_asn)  # VR4
        self.configBgp(self.app_b, segment=self.red_segment, asn=self.bgp_asn, rtr_id=self.rtr_id_red_seg)
        self.addBgpPeer(self.app_b, segment=self.red_segment, peer_ip=self.vr_g1_ips[8], peer_asn=self.nbr_asn)  # VR9

        self.configOspf(self.app_b, segment=self.default_segment, rtr_id=self.rtr_id_def_seg)
        self.addArea(self.app_b, segment=self.default_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[2], segment=self.default_segment)  # wan2

        self.configOspf(self.app_b, segment=self.red_segment, rtr_id=self.rtr_id_red_seg)
        self.addArea(self.app_b, segment=self.red_segment)
        self.addOspfInterface(self.app_b, self.ecvb_intfs[5], segment=self.red_segment)  # lan2

        assert_true(self.isBgpPeersStateEstablished(self.app_b, segment=self.default_segment, peers=[self.vr_g1_ips[3]]))
        assert_true(self.isBgpPeersStateEstablished(self.app_b, segment=self.red_segment, peers=[self.vr_g1_ips[8]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[6]]))
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.red_segment, neighbors=[self.vr_g1_ips[4]]))
        time.sleep(30)

        self.step.genStep('Verify E1 & E2 routes the vrs on the %s segment.' % self.default_segment)
        self.__verifyE1E2IaVrRts(self.exp_e1_e2_ia_rts_in_vrs_def_segment)

        self.step.genStep('Verify E1 & E2 routes the vrs on the %s segment.' % self.red_segment)
        self.__verifyE1E2IaVrRts(self.exp_e1_e2_ia_rts_in_vrs_red_segment)

    def __verifyE1E2IaVrRts(self, exp_rts_data=[]):
        for data in exp_rts_data:
            vr = data[0]
            vr_rts = self.getVrOspfRoutes(vr['vr_sess'], full_details=True)
            if 'E1' in list(data[1].keys()):
                self.step.genStep('Verifying E1 routes on the the vr: %s.' % vr['name'])
                e1_rts = [rt['prefix'] for rt in [x for x in vr_rts if x['code'] == 'E1']]
                assert_true(all([True if x in e1_rts else False for x in data[1]['E1']]), 'One or more expected E1 routes %s are missing on the vr %s.' % (data[1]['E1'], vr['name']))
            if 'E2' in list(data[1].keys()):
                self.step.genStep('Verifying E2 routes on the the vr: %s.' % vr['name'])
                e2_rts = [rt['prefix'] for rt in [x for x in vr_rts if x['code'] == 'E2']]
                assert_true(all([True if x in e2_rts else False for x in data[1]['E2']]), 'One or more expected E2 routes %s are missing on the vr %s.' % (data[1]['E2'], vr['name']))
            if 'IA' in list(data[1].keys()):
                self.step.genStep('Verifying IA routes on the the vr: %s.' % vr['name'])
                ia_rts = [rt['prefix'] for rt in [x for x in vr_rts if x['code'] == 'IA']]
                assert_true(all([True if x in ia_rts else False for x in data[1]['IA']]), 'One or more expected IA routes %s are missing on the vr %s.' % (data[1]['IA'], vr['name']))

    def tearDown(self):
        try:
            appliancePostBySp(RestURL.ROUTE_REDIST_MAP_OSPF_OUT, self.org_maps_ospf_out, self.app_b)
            for vr in self.bgp_vrs:
                removeVRBGPOSPF(vr['vr_sess'], rm_type='bgp')
            for vr in self.ospf_vrs:
                removeVRBGPOSPF(vr['vr_sess'], rm_type='ospf')
            for segment in self.segments:
                self.disableOspf(self.app_b, segment)
                self.disableBgp(self.app_b, segment)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

