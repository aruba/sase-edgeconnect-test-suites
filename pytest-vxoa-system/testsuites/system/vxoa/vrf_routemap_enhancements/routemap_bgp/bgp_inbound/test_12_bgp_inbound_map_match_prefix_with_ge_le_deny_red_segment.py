import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_12_bgp_inbound_map_match_prefix_with_ge_le_deny_red_segment
]
class Test12BgpInboundMapMatchPrefixWithGeLeDenyRedSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63352: Config BGP inbound route map match prefix with ge & le; set action: deny and verify it works fine in red segment.
    Testbed: SQA_Auto_VRF6
    ECVA configurations done in setup testcase:  BGP configured between lan1 & vr1 on the Red Segment
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on VR2
    Use match criteria: rule: 100 prefix <redacted-ip>/16 ge 18 le 22, set action deny
                        rule: 110 prefix <redacted-ip>/16, set action permit
    Verify appliance only installs routes <redacted-ip>/16, <redacted-ip>/17, <redacted-ip>/23, <redacted-ip>/24 with default metric 250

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
        self.map_type_bgp_in = self.drive_data["map_type"][2]
        self.metric = '250'
        self.tga2_eth1 = self.tb_params['tga2-eth1']
        self.prefix_allow = self.vr1_prefixes[0] + ' | ' + '.'.join(self.tga2_eth1.split('.')[:3]) + '.0/24'
        self.prefix_deny = self.vr1_prefixes[0] + ' ge 18 le 22'
        self.exp_prefixes = self.vr1_prefixes[:2] + self.vr1_prefixes[7:]
        self.unexp_prefixes = self.vr1_prefixes[2:7]
        self.org_bgp_inbound_rtmap = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.ecva)

    def test_12_BgpInboundMapMatchPrefixWithGeLeDenyRedSegment(self):
        self.step.genStep("Config rule %s, match criteria: prefix %s, set action: %s on the route map %s." % (self.prio1, self.prefix_deny, self.set_action_deny, self.red_seg_bgp_in_rtmap))
        self.add_redistribution_map(self.ecva, self.red_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio1, self.src_proto,
                                    action=self.set_action_deny, match_prefix=self.prefix_deny)
        self.step.genStep("Config rule %s, match criteria: prefix %s, set action: %s on the route map %s." % (self.prio2, self.prefix_allow, self.set_action_permit, self.red_seg_bgp_in_rtmap))
        self.add_redistribution_map(self.ecva, self.red_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio2, self.src_proto,
                                    action=self.set_action_permit, match_prefix=self.prefix_allow)
        time.sleep(10)
        bgp_rts_data = self.getSpBgpRoutes(self.ecva, self.red_segment, full_details=True)
        self.step.genInfo("BGP routes on %s on %s segment are: %s" % (self.ecva['name'], self.red_segment, str(bgp_rts_data)))
        subnets = [x['subnet'] for x in bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the appliance %s %s segment." % (self.exp_prefixes, self.ecva['name'], self.red_segment))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))
        self.step.genStep("Verify the prefixes %s not present in BGP routes on the appliance %s %s segment." % (self.unexp_prefixes, self.ecva['name'], self.red_segment))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s on the appliance %s %s segment." % (self.exp_prefixes, self.metric, self.ecva['name'], self.red_segment))
        bgp_rts_with_exp_prefix_and_metric = [x for x in bgp_rts_data if x['subnet'] in self.exp_prefixes and x['metric'] == int(self.metric)]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep("Restore the routemap: %s on the appliance %s." % (self.red_seg_bgp_in_rtmap, self.ecva['name']))
            appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_IN, self.org_bgp_inbound_rtmap, self.ecva)
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

