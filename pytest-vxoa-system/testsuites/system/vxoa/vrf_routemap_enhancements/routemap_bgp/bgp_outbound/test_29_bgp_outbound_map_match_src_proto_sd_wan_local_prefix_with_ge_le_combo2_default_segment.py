import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_29_bgp_outbound_map_match_src_proto_sd_wan_local_prefix_with_ge_le_combo2_default_segment
]
class Test29BgpOutboundMapMatchSrcProtoSdWanLocalPrefixWithGeLeCombo2DefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63390: Config BGP outbound route map match prefix with le & combination separated by | and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    Configurations done in setup testcase:  BGP configured between wan2 & vr2 on ECVA Default Segment 
                                            Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on ECVB default segment.
    Use match criteria: source Protocol: SD-WAN (Local/Static), prefix: <redacted-ip>/20 ge 22 le 23 | <redacted-ip>/16 le 18, set metric: 105
    Verify appliance ECVA redistributes SD-WAN static routes from <redacted-ip>/16 to <redacted-ip>/18, <redacted-ip>/22, <redacted-ip>/23 with metric of "105" to it's BGP peer VR2.

    author: npadala
    Feature: BGP, SD-WAN, SDWAN, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][1]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.metric = '105'
        self.match_prefix = self.ecvb_def_seg_static_prefixes[4] + ' ge 22 le 23 | ' + self.ecvb_def_seg_static_prefixes[0] + ' le 18'
        self.exp_prefixes = self.ecvb_def_seg_static_prefixes[:3] + self.ecvb_def_seg_static_prefixes[6:8]
        self.unexp_prefixes = self.ecvb_def_seg_static_prefixes[3:6] + [self.ecvb_def_seg_static_prefixes[8]]
        self.vr2 = createSpecificVRInfo([self.tb_vrs[1]])[0]

    def test_29_BgpOutboundMapMatchSrcProtoSdWanLocalPrefixWithGeLeCombo2DefaultSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.metric, self.default_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecva, self.default_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, match_prefix=self.match_prefix)
        time.sleep(30)
        vr2_bgp_rts_data = self.getVrBgpRoutes(self.vr2['vr_sess'], full_details=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr2['name'], str(vr2_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr2_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr2['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))
        self.step.genStep("Verify the prefixes %s not present in BGP routes on the %s." % (self.unexp_prefixes, self.vr2['name']))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s on the %s." % (self.exp_prefixes, self.metric, self.vr2['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr2_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr2])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

