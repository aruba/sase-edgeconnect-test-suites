import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_00_aa_bgp_routemap_enhancements_setup
]
class TestAaBgpRoutemapEnhancementsSetup(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63340: Enable segmentation, add Red segment, assign segments to lan interfaces and assign labels to wan interfaces.
    Create overlay and apply overlay.
    Create subshare out route maps for default and Red segments and assign and also add local bgp communities.
    Add static routes in Appliance A & Appliance B in both default and Red segments also in VRs.
    Config bgp outbound route maps in VR7, VR4 and add community
    Config OSPF in Appliance B Red segment.
    Create BGP inbound & outbound route maps on the appliance A & B.
    Config BGP in Appliance A default and Red segments, Appliance B default and Red segments.

    Testbed: SQA_Auto_VRF6
    ECVA deployment: lan0 - Default, lan1 - Red
    Default Segment: EBGP: wan2 -- vr2
    Red segment: IBGP: lan1 -- vr1

    ECVB deployment: lan0 - Default, lan1 - Red, lan2 - Red, lan3 - Default
    Default Segment: IBGP: lan3 -- VR9
                     EBGP: wan2 -- VR7
    Red Segment: IBGP: lan1 -- VR4
                 OSPF: lan2 -- VR5
    author: npadala
    """

    def init(self):
        self.BIO = self.drive_data["BIO"][0]
        self.vr_names = [self.tb_vrs[0], self.tb_vrs[1], self.tb_vrs[3], self.tb_vrs[4], self.tb_vrs[6], self.tb_vrs[8]]  # using VR1, VR2, VR4, VR5, VR7 and VR9
        self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr1 = self.vrs[0]
        self.vr2 = self.vrs[1]
        self.vr4 = self.vrs[2]
        self.vr5 = self.vrs[3]
        self.vr7 = self.vrs[4]
        self.vr9 = self.vrs[5]
        self.sp_bgp_asn = 100
        self.vr1_bgp_asn = 100
        self.vr2_bgp_asn = 200
        self.vr4_bgp_asn = 100
        self.vr7_bgp_asn = 300
        self.vr9_bgp_asn = 100
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][3]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_in = self.drive_data["map_type"][2]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.default_subsh_out_rtmap = self.drive_data["default_subsh_out_rtmap"][0]
        self.ecva_default_seg_rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.ecva_red_seg_rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.ecvb_default_seg_rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.ecvb_red_seg_rtr_id = "%s.%s.%s.%s" % (random.randint(1, 126), random.randint(1, 254), random.randint(1, 254), random.randint(1, 254))
        self.ecvb_def_seg_bgp_local_comm = ','.join(self.drive_data["ecvb_def_seg_bgp_local_comm"])
        self.ecvb_red_seg_bgp_local_comm = ','.join(self.drive_data["ecvb_red_seg_bgp_local_comm"])
        self.vr7_bgp_comm = ' '.join(self.drive_data["vr7_bgp_comm"])
        self.vr4_bgp_comm = ' '.join(self.drive_data["vr4_bgp_comm"])
        self.vrs_bgp_out_rtmap = self.drive_data["vrs_bgp_out_rtmap"][0]
        self.ospf_on_vr = {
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

    def test_00_AaBgpRoutemapEnhancementsSetup(self):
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

        self.sp_b = OSPF_SP_lib(self.ecvb_session, self.sps)
        self.step.genStep('Create sub share out route map %s on the appliance %s.' % (self.default_seg_subsh_out_rtmap, self.ecvb['name']))
        self.sp_b.createRoutemapSub(self.ecvb, self.default_seg_subsh_out_rtmap)

        self.step.genStep('Create sub share out route map %s on the appliance %s.' % (self.red_seg_subsh_out_rtmap, self.ecvb['name']))
        self.sp_b.createRoutemapSub(self.ecvb, self.red_seg_subsh_out_rtmap)

        self.step.genStep('Assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.default_seg_subsh_out_rtmap, self.default_segment, self.ecvb['name']))
        self.step.genStep('Assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.red_seg_subsh_out_rtmap, self.red_segment, self.ecvb['name']))
        system = applianceGetBySp(RestURL.SYSTEM, self.ecvb)
        default_segment_id = str(self.get_segment_id(self.default_segment))
        red_segment_id = str(self.get_segment_id(self.red_segment))
        system['auto_subnet']['vrf'][default_segment_id]['rtmap_to_subshare'] = self.default_seg_subsh_out_rtmap
        system['auto_subnet']['vrf'][red_segment_id]['rtmap_to_subshare'] = self.red_seg_subsh_out_rtmap
        system['auto_subnet']['vrf'][default_segment_id]['add_local_communities'] = True
        system['auto_subnet']['vrf'][default_segment_id]['local_communities'] = self.ecvb_def_seg_bgp_local_comm
        system['auto_subnet']['vrf'][red_segment_id]['add_local_communities'] = True
        system['auto_subnet']['vrf'][red_segment_id]['local_communities'] = self.ecvb_red_seg_bgp_local_comm
        appliancePostBySp(RestURL.SYSTEM, system, self.ecvb)

        self.step.genStep('Assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.default_subsh_out_rtmap, self.default_segment, self.ecva['name']))
        self.step.genStep('Assign the sub share out route map %s to the %s segment on the appliance %s.' % (self.default_subsh_out_rtmap, self.red_segment, self.ecva['name']))
        system = applianceGetBySp(RestURL.SYSTEM, self.ecva)
        default_segment_id = str(self.get_segment_id(self.default_segment))
        red_segment_id = str(self.get_segment_id(self.red_segment))
        system['auto_subnet']['vrf'][default_segment_id]['rtmap_to_subshare'] = self.default_subsh_out_rtmap
        system['auto_subnet']['vrf'][red_segment_id]['rtmap_to_subshare'] = self.default_subsh_out_rtmap
        appliancePostBySp(RestURL.SYSTEM, system, self.ecva)

        self.step.genStep('Add static routes on the %s segment on the appliance %s.' % (self.default_segment, self.ecva['name']))
        self.addStaticRoutesOnSp(self.ecva, self.default_segment, prefixes=self.ecva_def_seg_static_prefixes)
        self.step.genStep('Add static routes on the %s segment on the appliance %s.' % (self.red_segment, self.ecva['name']))
        self.addStaticRoutesOnSp(self.ecva, self.red_segment, prefixes=self.ecva_red_seg_static_prefixes)

        self.step.genStep('Add static routes on the %s segment on the appliance %s.' % (self.default_segment, self.ecvb['name']))
        self.addStaticRoutesOnSp(self.ecvb, self.default_segment, prefixes=self.ecvb_def_seg_static_prefixes)
        self.step.genStep('Add static routes on the %s segment on the appliance %s.' % (self.red_segment, self.ecvb['name']))
        self.addStaticRoutesOnSp(self.ecvb, self.red_segment, prefixes=self.ecvb_red_seg_static_prefixes)

        self.step.genStep('Configure static routes on VRs.')
        self.confStaticRtsInVr()

        for segment in self.segments:
            self.disableOspf(self.ecva, segment)
            self.disableOspf(self.ecvb, segment)
            self.disableBgp(self.ecva, segment)
            self.disableBgp(self.ecvb, segment)

        self.configOspfOnVR()

        self.configOspf(self.ecvb, segment=self.red_segment, rtr_id=self.ecvb_red_seg_rtr_id)
        self.addArea(self.ecvb, segment=self.red_segment)
        self.addOspfInterface(self.ecvb, self.ecvb_intfs[5], segment=self.red_segment)  # lan2

        assert_true(self.isOspfNeighborsStateFull(self.ecvb, segment=self.red_segment, neighbors=[self.vr_g1_ips[4]]))

        for sp in self.sps:
            self.add_redistribution_map(sp, self.default_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio, self.src_proto, action=self.set_action)
            self.add_redistribution_map(sp, self.red_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio, self.src_proto, action=self.set_action)
            self.add_redistribution_map(sp, self.default_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto, action=self.set_action)
            self.add_redistribution_map(sp, self.red_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto, action=self.set_action)

        self.configBgpOnVR(self.vr1, self.ecva_lan_ips[1], self.vr1_bgp_asn)  # VR1 & Appliance A - lan1
        self.configBgpOnVR(self.vr2, self.ecva_wan_ips[2], self.vr2_bgp_asn)  # VR2 & Appliance A - wan2
        self.configBgpOnVR(self.vr4, self.ecvb_lan_ips[1], self.vr4_bgp_asn)  # VR4 & Appliance B - lan1
        self.configBgpOnVR(self.vr7, self.ecvb_wan_ips[2], self.vr7_bgp_asn)  # VR7 & Appliance B - wan2
        self.configBgpOnVR(self.vr9, self.ecvb_lan_ips[3], self.vr9_bgp_asn)  # VR9 & Appliance B - lan3

        self.step.genStep('Configure bgp out bound route map "%s" on %s' % (self.vrs_bgp_out_rtmap, self.vr7['name']))
        vr_cmds = ['conf t', 'router bgp %s' % self.vr7_bgp_asn, 'neighbor %s send-community' % self.ecvb_wan_ips[2],
                   'neighbor %s route-map %s out' % (self.ecvb_wan_ips[2], self.vrs_bgp_out_rtmap), 'exit',
                   'route-map %s permit 10' % self.vrs_bgp_out_rtmap, 'set community %s' % self.vr7_bgp_comm, 'end']
        for cmd in vr_cmds:
            self.vr7['vr_sess'].execute(cmd)

        self.step.genStep('Configure bgp out bound route map "%s" on %s' % (self.vrs_bgp_out_rtmap, self.vr4['name']))
        vr_cmds = ['conf t', 'router bgp %s' % self.vr4_bgp_asn, 'neighbor %s send-community' % self.ecvb_lan_ips[1],
                   'neighbor %s route-map %s out' % (self.ecvb_lan_ips[1], self.vrs_bgp_out_rtmap), 'exit',
                   'route-map %s permit 10' % self.vrs_bgp_out_rtmap, 'set community %s' % self.vr4_bgp_comm, 'end']
        for cmd in vr_cmds:
            self.vr4['vr_sess'].execute(cmd)

        self.configBgp(self.ecva, segment=self.default_segment, asn=self.sp_bgp_asn, rtr_id=self.ecva_default_seg_rtr_id)
        self.addBgpPeer(self.ecva, segment=self.default_segment, peer_ip=self.vr_g1_ips[1], peer_asn=self.vr2_bgp_asn, rtmap_inbound=self.default_seg_bgp_in_rtmap, rtmap_outbound=self.default_seg_bgp_out_rtmap)  # VR2

        self.configBgp(self.ecva, segment=self.red_segment, asn=self.sp_bgp_asn, rtr_id=self.ecva_red_seg_rtr_id)
        self.addBgpPeer(self.ecva, segment=self.red_segment, peer_ip=self.vr_g1_ips[0], peer_asn=self.vr1_bgp_asn, rtmap_inbound=self.red_seg_bgp_in_rtmap, rtmap_outbound=self.red_seg_bgp_out_rtmap)  # VR1

        self.configBgp(self.ecvb, segment=self.red_segment, asn=self.sp_bgp_asn, rtr_id=self.ecvb_red_seg_rtr_id)
        self.addBgpPeer(self.ecvb, segment=self.red_segment, peer_ip=self.vr_g1_ips[3], peer_asn=self.vr4_bgp_asn, rtmap_inbound=self.red_seg_bgp_in_rtmap, rtmap_outbound=self.red_seg_bgp_out_rtmap)  # VR4

        self.configBgp(self.ecvb, segment=self.default_segment, asn=self.sp_bgp_asn, rtr_id=self.ecvb_default_seg_rtr_id)
        self.addBgpPeer(self.ecvb, segment=self.default_segment, peer_ip=self.vr_g1_ips[6], peer_asn=self.vr7_bgp_asn, rtmap_inbound=self.default_seg_bgp_in_rtmap, rtmap_outbound=self.default_seg_bgp_out_rtmap)  # VR7

        self.configBgp(self.ecvb, segment=self.default_segment, asn=self.sp_bgp_asn, rtr_id=self.ecvb_default_seg_rtr_id)
        self.addBgpPeer(self.ecvb, segment=self.default_segment, peer_ip=self.vr_g1_ips[8], peer_asn=self.vr9_bgp_asn, rtmap_inbound=self.default_seg_bgp_in_rtmap, rtmap_outbound=self.default_seg_bgp_out_rtmap)  # VR9

        assert_true(self.isBgpPeersStateEstablished(self.ecva, self.default_segment, peers=[self.vr_g1_ips[1]]))
        assert_true(self.isBgpPeersStateEstablished(self.ecva, self.red_segment, peers=[self.vr_g1_ips[0]]))
        assert_true(self.isBgpPeersStateEstablished(self.ecvb, self.red_segment, peers=[self.vr_g1_ips[3]]))
        assert_true(self.isBgpPeersStateEstablished(self.ecvb, self.default_segment, peers=[self.vr_g1_ips[6], self.vr_g1_ips[8]]))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

