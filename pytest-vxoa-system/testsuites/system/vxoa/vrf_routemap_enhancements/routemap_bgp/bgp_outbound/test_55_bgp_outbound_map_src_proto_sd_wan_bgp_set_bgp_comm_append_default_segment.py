import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_55_bgp_outbound_map_src_proto_sd_wan_bgp_set_bgp_comm_append_default_segment
]
class Test55BgpOutboundMapSrcProtoSdwanBgpSetBgpCommAppendDefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63416: Config BGP outbound route map match src protocol SDWAN BGP, bgp communities with append and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  BGP is configured between wan2 & vr7 on the Default Segment
                                                 Static routes from <redacted-ip>/16 to <redacted-ip>/24 are configured on VR7.
                                                 BGP communities "1100:1200,1300:1400,1500:1600" added on bgp outbound map on VR7.
                                                 ECVB learnt the routes from <redacted-ip>/16 to <redacted-ip>/24 via BGP with the community "1100:1200 1300:1400 1500:1600".
                                                 Enabled 'Tag BGP communities to routes' and added communities '3100:3200,3300:3400,3500:3600' on Default segment.
    ECVA configuration done in setup testcase: BGP is configured between wan1 & vr2 on Default segment.
                                               ECVA learnt the bgp routes from <redacted-ip>/16 to <redacted-ip>/24 
                                               with the communities '1100:1200,1300:1400,1500:1600,3100:3200,3300:3400,3500:3600' via SD-WAN.
    
    On ECVA Use match criteria: source Protocol: SD-WAN (BGP), prefix: <redacted-ip>/16, set actions: bgp community: 9000:9100, append, set metric: 80
    Verify ECVA redistributes SD-WAN BGP routes from <redacted-ip>/16 to <redacted-ip>/24  to it's peer VR2 with metric of "80" and
    with bgp community 9000:9100 appended to the existing community 1100:1200,1300:1400,1500:1600,3100:3200,3300:3400,3500:3600.

    author: npadala
    Feature: BGP, sd-wan, sdwan, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][5]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_in = self.drive_data["map_type"][2]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.metric = '80'
        self.bgp_comm = '9000:9100'
        self.bgp_comm_action = self.drive_data['set_bgp_comm_actions'][0]
        self.ecvb_default_seg_existing_bgp_comm = ' '.join(self.drive_data["ecvb_def_seg_bgp_local_comm"])
        self.vr7_rts_existing_bgp_comm = ' '.join(self.drive_data["vr7_bgp_comm"])
        self.match_prefix = self.vr7_prefixes[0]
        self.exp_prefixes = self.vr7_prefixes[:]
        self.vr2 = createSpecificVRInfo([self.tb_vrs[1]])[0]

    def test_55_BgpOutboundMapSrcProtoSdwanBgpSetBgpCommAppendDefaultSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, on the route map %s." % (self.src_proto, self.default_seg_bgp_in_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio, self.src_proto, action=self.set_action)
        
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set bgp commu: %s, bgp comm action: %s, metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.bgp_comm, self.bgp_comm_action, self.metric, self.default_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecva, self.default_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, set_bgp_community=self.bgp_comm,
                                    set_bgp_comm_action=self.bgp_comm_action, match_prefix=self.match_prefix)
        time.sleep(30)
        vr2_bgp_rts_data = self.getVrBgpRoutes(self.vr2['vr_sess'], full_details=True, community=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr2['name'], str(vr2_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr2_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr2['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s, bgp comm %s appended to the existing comm %s on the %s." % (self.exp_prefixes, self.metric, self.bgp_comm, self.ecvb_default_seg_existing_bgp_comm + ' ' + self.vr7_rts_existing_bgp_comm, self.vr2['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr2_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric and self.bgp_comm in x['community'] and self.ecvb_default_seg_existing_bgp_comm in x['community'] and self.vr7_rts_existing_bgp_comm in x['community']]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr2])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

