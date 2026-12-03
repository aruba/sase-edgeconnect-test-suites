import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_40_bgp_outbound_map_match_src_proto_sd_wan_ospf_prefix_with_le_combo1_red_segment
]
class Test40BgpOutboundMapMatchSrcProtoSdWanOspfPrefixWithLeCombo1RedSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63401: Config BGP outbound route map match prefix with le and combination separated by | and verify it works fine in Red segment.
    Testbed: SQA_Auto_VRF6
    Configurations done in setup testcase:  BGP configured between lan1 & VR1 on the ECVA Red Segment.
                                            OSPF configured between lan2 & VR5 on the ECVB Red Segment    
                                            Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on VR5.
    Use match criteria: source Protocol: SD-WAN (OSPF), prefix: <redacted-ip>/16 le 18 | <redacted-ip>/22, set metric: 33333
    Verify appliance ECVA redistributes the SD-WAN OSPF routes from <redacted-ip>/16 to <redacted-ip>/18 & from <redacted-ip>/22 to <redacted-ip>/24 with metric of "33333" to it's BGP peer VR1.

    author: npadala
    Feature: BGP, OSPF, SD-WAN, SDWAN, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][4]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.metric = '33333'
        self.match_prefix = self.vr5_prefixes[0] + ' le 18 | ' + self.vr5_prefixes[6]
        self.exp_prefixes = self.vr5_prefixes[:3] + self.vr5_prefixes[6:]
        self.unexp_prefixes = self.vr5_prefixes[3:6]
        self.vr1 = createSpecificVRInfo([self.tb_vrs[0]])[0]

    def test_40_BgpOutboundMapMatchSrcProtoSdWanOspfPrefixWithLeCombo1RedSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.metric, self.red_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecva, self.red_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, match_prefix=self.match_prefix)
        time.sleep(30)
        vr1_bgp_rts_data = self.getVrBgpRoutes(self.vr1['vr_sess'], full_details=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr1['name'], str(vr1_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr1_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr1['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))
        self.step.genStep("Verify the prefixes %s not present in BGP routes on the %s." % (self.unexp_prefixes, self.vr1['name']))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s on the %s." % (self.exp_prefixes, self.metric, self.vr1['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr1_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

