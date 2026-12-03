import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_18_bgp_outbound_map_match_src_proto_bgp_prefix_with_ge_le_deny_default_segment
]
class Test18BgpOutboundMapMatchSrcProtoBgpPrefixWithGeLeDenyDefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63379: Config BGP outbound route map match prefix with ge, le; set action deny and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  BGP configured between wan2 & VR7, lan3 & VR9 on the Default Segment.
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 VR7.
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 VR9.
    Use match criteria: rule 100: source Protocol: BGP, prefix <redacted-ip>/20 ge 20 le 20, set action deny
                        rule 110: source Protocol: BGP, prefix <redacted-ip>/16, set action: permit, metric: 55
    Verify appliance redistributes the BGP routes (learnt from the peer VR7) from <redacted-ip>/16 to <redacted-ip>/24 excluding <redacted-ip>/20 with the metric of "55" to it's peer VR9.

    author: npadala
    Feature: BGP, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio1 = self.drive_data["prio"][0]
        self.prio2 = str(int(self.prio1) + 10)
        self.src_proto = self.drive_data["src_proto"][3]
        self.set_action_permit = self.drive_data["set_action"][0]
        self.set_action_deny = self.drive_data["set_action"][1]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.map_type_bgp_in = self.drive_data["map_type"][2]
        self.metric = '55'
        self.prefix_allow = self.vr7_prefixes[0]
        self.prefix_deny = self.vr7_prefixes[4] + ' ge 20 le 20'
        self.exp_prefixes = self.vr7_prefixes[:4] + self.vr7_prefixes[5:]
        self.unexp_prefixes = [self.vr7_prefixes[4]]
        self.org_bgp_outbound_rtmap = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.ecvb)
        self.vr9 = createSpecificVRInfo([self.tb_vrs[8]])[0]

    def test_18_BgpOutboundMapMatchSrcProtoBgpPrefixWithGeLeDenyDefaultSegment(self):
        self.step.genStep("Config match criteria: src proto: %s, set action: %s on the route map %s." % (self.src_proto, self.set_action_permit, self.default_seg_bgp_in_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio1, self.src_proto, action=self.set_action_permit)

        self.step.genStep("Config rule: %s, match criteria: src proto - %s, prefix - %s, set action: %s on the route map %s." % (self.prio1, self.src_proto, self.prefix_deny, self.set_action_deny, self.default_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio1, self.src_proto,
                                    action=self.set_action_deny, match_prefix=self.prefix_deny)

        self.step.genStep("Config rule: %s, match criteria: src proto - %s, prefix - %s, set action: %s, metric: %s on the route map %s." % (self.prio2, self.src_proto, self.prefix_allow, self.set_action_permit, self.metric, self.default_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio2, self.src_proto,
                                    action=self.set_action_permit, set_bgp_med=self.metric, match_prefix=self.prefix_allow)
        time.sleep(30)
        vr9_bgp_rts_data = self.getVrBgpRoutes(self.vr9['vr_sess'], full_details=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr9['name'], str(vr9_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr9_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr9['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))
        self.step.genStep("Verify the prefixes %s not present in BGP routes on the %s." % (self.unexp_prefixes, self.vr9['name']))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s on the %s." % (self.exp_prefixes, self.metric, self.vr9['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr9_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep("Restore the routemap: %s on the appliance %s." % (self.red_seg_bgp_out_rtmap, self.ecvb['name']))
            appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.org_bgp_outbound_rtmap, self.ecvb)
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr9])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

