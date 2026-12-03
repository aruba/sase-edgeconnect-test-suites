import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_17_bgp_outbound_map_match_src_proto_bgp_prefix_with_ge_le_combo2_default_segment
]
class Test17BgpOutboundMapMatchSrcProtoBgpPrefixWithGeLeCombo2DefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63378: Config BGP outbound route map match prefix with ge, le combination separated by | and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  BGP configured between wan2 & VR7, lan3 & VR9 on the Default Segment.
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 VR7.
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 VR9.
    Use match criteria: source Protocol: bgp, prefix: <redacted-ip>/22 ge 22 le 23 | 162.20.0/23, set metric: 73
    Verify appliance redistributes the BGP routes (learnt from the peer VR9) from <redacted-ip>/22 to <redacted-ip>/24  with metric of "73" to it's peer VR7.

    author: npadala
    Feature: BGP, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][3]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.map_type_bgp_in = self.drive_data["map_type"][2]
        self.metric = '73'
        self.match_prefix = self.vr9_prefixes[6] + ' ge 22 le 23 | ' + self.vr9_prefixes[8]
        self.exp_prefixes = self.vr9_prefixes[6:]
        self.unexp_prefixes = self.vr9_prefixes[:6]
        self.vr7 = createSpecificVRInfo([self.tb_vrs[6]])[0]

    def test_17_BgpOutboundMapMatchSrcProtoBgpPrefixWithGeLeCombo2DefaultSegment(self):
        self.step.genStep("Config match criteria: src proto: %s, set action: %s on the route map %s." % (self.src_proto, self.set_action, self.default_seg_bgp_in_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio, self.src_proto, action=self.set_action)

        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.metric, self.default_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric,match_prefix=self.match_prefix)
        time.sleep(30)
        vr7_bgp_rts_data = self.getVrBgpRoutes(self.vr7['vr_sess'], full_details=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr7['name'], str(vr7_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr7_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr7['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))
        self.step.genStep("Verify the prefixes %s not present in BGP routes on the %s." % (self.unexp_prefixes, self.vr7['name']))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s on the %s." % (self.exp_prefixes, self.metric, self.vr7['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr7_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr7])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

