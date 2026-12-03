import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_sdwan,
    pytest.mark.test_00_aa_sdwan_routemap_enhancements_setup
]
class TestAaSdwanRoutemapEnhancementsSetup(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63442: Enable segmentation, add Red segment, assign segments to lan interfaces and assign labels to wan interfaces.
    Create overlay and apply overlay.
    Create SDWAN outbound route maps on the appliance B and assign.
    Add static routes in Appliance B default and Red segments also in VRs.
    Config OSPF in Appliance B Default segment.
    Config eBGP in Applinace B Red segment.

    Testbed: SQA_Auto_VRF6
    ECVA deployment: lan0 - Default, lan1 - Red

    ECVB deployment: lan0 - Default, lan1 - Red, lan2 - Red, lan3 - Default
    Default Segment: OSPF: lan3 -- VR9
    Red Segment: EBGP: lan1 -- VR4

    author: npadala
    Feature: BGP, OSPF, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.BIO = self.drive_data["BIO"][0]
        self.vr_names = [self.tb_vrs[3], self.tb_vrs[8]]  # using VR4 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr4 = self.vrs[0]
        self.vr9 = self.vrs[1]
        self.sp_bgp_asn = 100
        self.vr4_bgp_asn = 200
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][0]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_subsh_out = self.drive_data["map_type"][0]
        self.ecvb_default_seg_rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.ecvb_red_seg_rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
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
                                    [self.ecvb_lan_nw_ids[3], self.ospf_wildcard_mask, self.ospf_area]
                                ]
                            }
                        }

    def test_00_AaSdwanRoutemapEnhancementsSetup(self):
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
        self.update_deployment_profile_vrf(self.ecva, interfaces=self.drive_data['ecva_interfaces'], labels=self.drive_data['ecva_labels'], vrfs=self.drive_data['ecva_vrfs'])
        self.update_deployment_profile_vrf(self.ecvb, interfaces=self.drive_data['ecvb_interfaces'], labels=self.drive_data['ecvb_labels'], vrfs=self.drive_data['ecvb_vrfs'])
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO, sps=[self.ecva, self.ecvb])

        self.add_redistribution_map(self.ecvb, self.default_seg_subsh_out_rtmap, self.map_type_subsh_out, self.prio, self.src_proto, action=self.set_action)
        self.add_redistribution_map(self.ecvb, self.red_seg_subsh_out_rtmap, self.map_type_subsh_out, self.prio, self.src_proto, action=self.set_action)

        self.step.genStep('Assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.default_seg_subsh_out_rtmap, self.default_segment, self.ecvb['name']))
        self.step.genStep('Assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.red_seg_subsh_out_rtmap, self.red_segment, self.ecvb['name']))
        system = applianceGetBySp(RestURL.SYSTEM, self.ecvb)
        default_segment_id = str(self.get_segment_id(self.default_segment))
        red_segment_id = str(self.get_segment_id(self.red_segment))
        system['auto_subnet']['vrf'][default_segment_id]['rtmap_to_subshare'] = self.default_seg_subsh_out_rtmap
        system['auto_subnet']['vrf'][red_segment_id]['rtmap_to_subshare'] = self.red_seg_subsh_out_rtmap
        appliancePostBySp(RestURL.SYSTEM, system, self.ecvb)

        self.step.genStep('Add static routes on the %s segment on the appliance %s.' % (self.default_segment, self.ecvb['name']))
        self.addStaticRoutesOnSp(self.ecvb, self.default_segment, prefixes=self.ecvb_def_seg_static_prefixes)
        self.step.genStep('Add static routes on the %s segment on the appliance %s.' % (self.red_segment, self.ecvb['name']))
        self.addStaticRoutesOnSp(self.ecvb, self.red_segment, prefixes=self.ecvb_red_seg_static_prefixes)

        self.step.genStep('Configure static routes on VRs.')
        self.confStaticRtsInVr()

        for segment in self.segments:
            self.disableOspf(self.ecva, segment)
            self.disableBgp(self.ecva, segment)
            self.disableOspf(self.ecvb, segment)
            self.disableBgp(self.ecvb, segment)

        self.configOspfOnVR()

        self.configOspf(self.ecvb, segment=self.default_segment, redist_map=self.default_seg_ospf_out_rtmap, rtr_id=self.ecvb_default_seg_rtr_id)
        self.addArea(self.ecvb, segment=self.default_segment)
        self.addOspfInterface(self.ecvb, self.ecvb_intfs[6], segment=self.default_segment)  # lan3

        assert_true(self.isOspfNeighborsStateFull(self.ecvb, segment=self.default_segment, neighbors=[self.vr_g1_ips[8]]))  # VR9

        self.configBgpOnVR(self.vr4, self.ecvb_lan_ips[1], self.vr4_bgp_asn)  # VR4 & Appliance B - lan1

        self.configBgp(self.ecvb, segment=self.red_segment, asn=self.sp_bgp_asn, rtr_id=self.ecvb_red_seg_rtr_id)
        self.addBgpPeer(self.ecvb, segment=self.red_segment, peer_ip=self.vr_g1_ips[3], peer_asn=self.vr4_bgp_asn)  # VR4

        assert_true(self.isBgpPeersStateEstablished(self.ecvb, self.red_segment, peers=[self.vr_g1_ips[3]]))


    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

