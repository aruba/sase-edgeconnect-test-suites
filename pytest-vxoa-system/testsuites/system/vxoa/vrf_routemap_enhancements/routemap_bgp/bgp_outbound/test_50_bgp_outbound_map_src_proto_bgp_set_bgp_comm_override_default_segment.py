import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_50_bgp_outbound_map_src_proto_bgp_set_bgp_comm_override_default_segment
]
class Test50BgpOutboundMapSrcProtoBgpSetBgpCommOverrideDefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63411: Config BGP outbound route map match src protocol bgp, bgp communities with override and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  BGP configured between wan2 & vr7 on the Default Segment
                                                 BGP configured between lan3 & vr9 on the Default Segment
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on VR7.
                                                 Bgp community 1100:1200,1300:1400,1500:1600 is configured on rtmap_bgp_out_vr in VR7.
                                                 ECVB learns the routes from <redacted-ip>/16 to <redacted-ip>/24 with bgp community "1100:1200,1300:1400,1500:1600" from VR7 via bgp.
    Use match criteria: source Protocol: BGP, prefix: <redacted-ip>/16 ge 17, set actions: bgp community: 600:700, override, set metric: 20
    Verify appliance redistributes routes from <redacted-ip>/17 to <redacted-ip>/24 with metric of "20" and
    with bgp community 600:700 overrides the existing community 1100:1200,1300:1400,1500:1600 to it's peer VR9.

    author: npadala
    Feature: BGP, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][3]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_in = self.drive_data["map_type"][2]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.metric = '70'
        self.bgp_comm = '600:700'
        self.bgp_comm_action = self.drive_data['set_bgp_comm_actions'][1]
        self.vr7_rts_existing_bgp_comm = ' '.join(self.drive_data["vr7_bgp_comm"])
        self.match_prefix = self.vr7_prefixes[0] + ' ge 17'
        self.exp_prefixes = self.vr7_prefixes[1:]
        self.vr9 = createSpecificVRInfo([self.tb_vrs[8]])[0]

    def test_50_BgpOutboundMapSrcProtoBgpSetBgpCommOverrideDefaultSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, on the route map %s." % (self.src_proto, self.default_seg_bgp_in_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio, self.src_proto, action=self.set_action)
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set bgp commu: %s, bgp comm action: %s, metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.bgp_comm, self.bgp_comm_action, self.metric, self.default_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, set_bgp_community=self.bgp_comm,
                                    set_bgp_comm_action=self.bgp_comm_action, match_prefix=self.match_prefix)
        time.sleep(30)
        vr9_bgp_rts_data = self.getVrBgpRoutes(self.vr9['vr_sess'], full_details=True, community=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr9['name'], str(vr9_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr9_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr9['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s, bgp comm %s overrides the existing comm %s on the %s." % (self.exp_prefixes, self.metric, self.bgp_comm, self.vr7_rts_existing_bgp_comm, self.vr9['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr9_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric and self.bgp_comm == x['community']]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr9])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

