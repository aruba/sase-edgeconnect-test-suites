import pytest
from templates.vxoa.system_vxoa_ospf_vrf_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ospf_nssa,
    pytest.mark.test_14_sp_not_in_nssa
]
class TestSpNotInNssa(SystemVxoaOspfVrf, TestCase):
    """
    VXOA-58855: Configure VRs in NSSA area and SP in other area (Not in NSSA area). Verift it works fine.
    Test bed: SQA_Auto_VRF6, Segmentation not enabled
    Appliance B, VR5 : BGP
    Appliance B, VR9: OSPF Area 0
    VR9, VR10: OSPF NSSA Area 1
    author: npadala
    """

    def init(self):
        self.vr_names = [self.tb_vrs[4], self.tb_vrs[8], self.tb_vrs[9]]   # using VR5, VR9, VR10
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr5 = self.vrs[0]
        self.vr9 = self.vrs[1]
        self.vr10 = self.vrs[2]
        self.vr9_g1_nw_id = '.'.join(self.vr_g1_ips[8].split('.')[:-1] + ['0'])
        self.vr9_g2_nw_id = '.'.join(self.vr_g2_ips[8].split('.')[:-1] + ['0'])
        self.vr10_g1_nw_id = '.'.join(self.vr_g1_ips[9].split('.')[:-1] + ['0'])
        self.vr9_vr10_lo_ips = self.vr9_lo_ips + self.vr10_lo_ips
        self.ospf_nssa_area = 1
        self.bgp_asn = 100
        self.nbr_asn = 100
        self.rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.app_b_static_rts = [x.split('/')[0] for x in self.app_b_default_seg_static_rts]
        self.exp_ospf_nssa_lsa7_rts_in_vr9 = self.vr10_lo_ips
        self.exp_ospf_lsa5_rts_in_vr9 = self.app_b_static_rts + self.vr5_lo_ips
        self.not_exp_ospf_rts_in_vr10 = self.app_b_static_rts + self.vr5_lo_ips
        self.exp_ospf_nssa_lsa7_rts_in_vr10 = self.vr9_lo_ips
        self.exp_ospf_ia_rt_in_vr10 = [self.vr9_g1_nw_id]
        self.exp_ospf_rts_in_app_b = self.vr9_lo_ips + self.vr10_lo_ips + [self.vr10_g1_nw_id]
        self.ospf_on_vr = {
                            '1': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[8],  # VR9
                                'redistribute': [['connected'],
                                                 ['static']],
                                'auth': [
                                    [self.ospf_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.ecvb_lan_nw_ids[3], self.ospf_wildcard_mask, self.ospf_area],
                                    [self.vr10_g1_nw_id, self.ospf_wildcard_mask, self.ospf_nssa_area]
                                ],
                                'nssa': [
                                    [self.ospf_nssa_area]
                                ]
                            },
                            '2': {
                                'process_id': self.ospf_proc_id,
                                'router_id': self.vr_g1_ips[4],     # VR10
                                'redistribute': [['connected'],
                                                 ['static'],
                                                 ['bgp 100']],
                                'auth': [
                                    [self.ospf_nssa_area, 'None', self.vr_intfs[0]]
                                ],
                                'network': [
                                    [self.vr9_g2_nw_id, self.ospf_wildcard_mask, self.ospf_nssa_area]
                                ],
                                'nssa': [
                                    [self.ospf_nssa_area]
                                ]
                            }
                          }

    def test_14_SpNotInNssa(self):
        self.configBgpOnVR(self.vr5, self.ecvb_lan_ips[2])  # BGP VR5 & Appliance B
        self.configOspfOnVR()

        self.deleteOspfInterface(self.app_b)
        self.deleteAreas(self.app_b)
        self.deleteBgpPeers(self.app_b)

        self.configBgp(self.app_b, asn=self.bgp_asn, rtr_id=self.rtr_id)
        self.addBgpPeer(self.app_b, peer_ip=self.vr_g1_ips[4], peer_asn=self.nbr_asn)  # VR5

        self.configOspf(self.app_b, rtr_id=self.rtr_id)
        self.addArea(self.app_b, area='0.0.0.0')
        self.addOspfInterface(self.app_b, self.ecvb_intfs[6], area='0.0.0.0')  # lan3

        assert_true(self.isBgpPeersStateEstablished(self.app_b, peers=[self.vr_g1_ips[4]]))  # VR5
        assert_true(self.isOspfNeighborsStateFull(self.app_b, segment=self.default_segment, neighbors=[self.vr_g1_ips[8]]))  # VR9
        time.sleep(60)

        vr9_ospf_routes = self.getVrOspfRoutes(self.vr9['vr_sess'], full_details=True)
        ospf_ext_type_2_rts = [x['prefix'] for x in vr9_ospf_routes if x['code'] == 'E2']
        ospf_nssa_ext_type_2_rts = [x['prefix'] for x in vr9_ospf_routes if x['code'] == 'N2']

        self.step.genStep("Verify appliance %s redistributes it's static routes and %s routes %s as LSA type 5 to %s ." % (self.app_b['name'], self.vr5['name'], self.exp_ospf_lsa5_rts_in_vr9, self.vr9['name']))
        assert_true(all([True if x in ospf_ext_type_2_rts else False for x in self.exp_ospf_lsa5_rts_in_vr9]), 'Expected OSPF routes %s are missing on %s.' % (self.exp_ospf_lsa5_rts_in_vr9, self.vr9['name']))
        self.step.genStep("Verify %s learned routes %s as lsa type 7 from %s." % (self.vr9['name'], self.exp_ospf_nssa_lsa7_rts_in_vr9, self.vr10['name']))
        assert_true(all([True if x in ospf_nssa_ext_type_2_rts else False for x in self.exp_ospf_nssa_lsa7_rts_in_vr9]), 'Expected OSPF routes %s are missing on %s.' % (self.exp_ospf_nssa_lsa7_rts_in_vr9, self.vr9['name']))

        vr10_ospf_routes = self.getVrOspfRoutes(self.vr10['vr_sess'], full_details=True)
        prefixes = [x['prefix'] for x in vr10_ospf_routes]
        ospf_ext_type_2_rts = [x['prefix'] for x in vr10_ospf_routes if x['code'] == 'E2']
        ospf_nssa_ext_type_2_rts = [x['prefix'] for x in vr10_ospf_routes if x['code'] == 'N2']
        ospf_inter_area_rts = [x['prefix'] for x in vr10_ospf_routes if x['code'] == 'IA']

        self.step.genStep("Verify %s learned routes %s as lsa type 7 from %s." % (self.vr10['name'], self.exp_ospf_nssa_lsa7_rts_in_vr10, self.vr9['name']))
        assert_true(all([True if x in ospf_nssa_ext_type_2_rts else False for x in self.exp_ospf_nssa_lsa7_rts_in_vr10]), 'Expected OSPF routes %s are missing on %s.' % (self.exp_ospf_nssa_lsa7_rts_in_vr10, self.vr10['name']))

        self.step.genStep("Verify %s learned ospf inter area routes %s ." % (self.vr10['name'], self.exp_ospf_ia_rt_in_vr10))
        assert_equal(self.exp_ospf_ia_rt_in_vr10, ospf_inter_area_rts, 'Expected OSPF inter areas routes %s are missing on %s.' % (self.exp_ospf_ia_rt_in_vr10, self.vr10['name']))
        assert_equal(len(ospf_ext_type_2_rts), 0)

        self.step.genStep("Verify %s blocks routes %s from %s and %s to %s." % (self.vr9['name'], self.not_exp_ospf_rts_in_vr10, self.app_b['name'], self.vr5['name'], self.vr10['name']))
        assert_false(all([True if x in prefixes else False for x in self.not_exp_ospf_rts_in_vr10]), 'one or more rts from %s are redistributed to %s from the appliance %s.' % (self.vr9_vr10_lo_ips, self.vr5['name'], self.app_b['name']))

        self.step.genStep("Verify appliance %s learned routes %s from %s and %s." % (self.app_b['name'], self.exp_ospf_rts_in_app_b, self.vr5['name'], self.vr9['name']))
        app_b_ospf_rts = self.getSpOspfRoutes(self.app_b)
        prefixes = [x.split('/')[0] for x in app_b_ospf_rts]
        assert_true(all([True if x in prefixes else False for x in self.exp_ospf_rts_in_app_b]), 'One or more expected OSPF routes from %s are missing on %s.' % (self.exp_ospf_rts_in_app_b, self.app_b['name']))
        self.verifySpToSpOspfRedist(self.app_b, self.app_a)

    def tearDown(self):
        try:
            self.removeOspfOnVRs()
            removeVRBGPOSPF(self.vr5['vr_sess'], rm_type='bgp')
            self.disableOspf(self.app_b)
            self.disableBgp(self.app_b)
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)