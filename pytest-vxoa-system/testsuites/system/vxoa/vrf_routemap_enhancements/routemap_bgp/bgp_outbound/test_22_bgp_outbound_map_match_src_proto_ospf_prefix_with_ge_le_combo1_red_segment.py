import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_22_bgp_outbound_map_match_src_proto_ospf_prefix_with_ge_le_combo1_red_segment
]
class Test22BgpOutboundMapMatchSrcProtoOspgPrefixWithGeLeCombo1RedSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63383: Config BGP outbound route map match prefix with the combination of ge, le separated by | and verify it works fine in Red segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  BGP configured b/w lan1 & VR4, OSPF configured b/w lan2 & VR5 on the Red Segment.
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on VR4.
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on VR5.
    Use match criteria: source Protocol: OSPF, prefix: <redacted-ip>/20 le 21 | <redacted-ip>/23 ge 23, set metric: 10
    Verify appliance redistributes the OSPF routes (learnt from the peer VR5) <redacted-ip>/20, <redacted-ip>/21, <redacted-ip>/23, <redacted-ip>/24 with the metric of "10" to it's BGP peer VR4.

    author: npadala
    Feature: BGP, OSPF, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][2]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.metric = '10'
        self.match_prefix = self.vr5_prefixes[4] + ' le 21 | ' + self.vr5_prefixes[7] + ' ge 23'
        self.exp_prefixes = self.vr5_prefixes[4:6] + self.vr5_prefixes[7:]
        self.unexp_prefixes = self.vr5_prefixes[:4] + [self.vr5_prefixes[6]]
        self.vr4 = createSpecificVRInfo([self.tb_vrs[3]])[0]

    def test_22_BgpOutboundMapMatchSrcProtoOspfPrefixWithGeLeCombo1RedSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set metric - %s on the route map %s." % (self.src_proto, self.match_prefix, self.metric, self.red_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.red_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, match_prefix=self.match_prefix)
        time.sleep(30)
        vr4_bgp_rts_data = self.getVrBgpRoutes(self.vr4['vr_sess'], full_details=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr4['name'], str(vr4_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr4_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr4['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))
        self.step.genStep("Verify the prefixes %s not present in BGP routes on the %s." % (self.unexp_prefixes, self.vr4['name']))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s on the %s." % (self.exp_prefixes, self.metric, self.vr4['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr4_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr4])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

