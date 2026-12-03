import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_sdwan,
    pytest.mark.test_18_sdwan_outbound_map_match_src_proto_ospf_prefix_with_ge_le_deny_default_segment
]
class Test18SdwanOutboundMapMatchSrcProtoOspfPrefixWithGeLeDenyDefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63460: Config SDWAN outbound route map match prefix with ge, le; set action: deny and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  OSPF is configured between lan3 and VR9 on default segment.
                                                 ECVB learns routes from <redacted-ip>/16 to <redacted-ip>/24 from it's OSPF peer VR9.
    Use match criteria: rule 100: source Protocol: OSPF, prefix <redacted-ip>/16 ge 21 le 24, set action deny
                        rule 110: source Protocol: OSPF, prefix <redacted-ip>/16, set action permit
    Verify appliance B redistributes routes from <redacted-ip>/16 to <redacted-ip>/20 with default metric of "20" to appliance A.

    author: npadala
    Feature: SD-WAN, Sdwan, OSPF, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio1 = self.drive_data["prio"][0]
        self.prio2 = str(int(self.prio1) + 10)
        self.src_proto = self.drive_data["src_proto"][2]
        self.set_action_permit = self.drive_data["set_action"][0]
        self.set_action_deny = self.drive_data["set_action"][1]
        self.map_type_subsh_out = self.drive_data["map_type"][0]
        self.metric = '20'
        self.prefix_allow = self.vr9_prefixes[0]
        self.prefix_deny = self.vr9_prefixes[0] + ' ge 21 le 24'
        self.exp_prefixes = self.vr9_prefixes[:5]
        self.unexp_prefixes = self.vr9_prefixes[5:]
        self.org_subsh_outbound_rtmap = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.ecvb)


    def test_18_SdwanOutboundMapMatchSrcProtoOspfPrefixWithGeLeDenyDefaultSegment(self):
        self.step.genStep("Config rule %s, match criteria: src proto-%s, prefix-%s, set action: %s on the route map %s." % (self.prio1, self.src_proto, self.prefix_deny, self.set_action_deny, self.default_seg_subsh_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_subsh_out_rtmap, self.map_type_subsh_out, self.prio1, self.src_proto, action=self.set_action_deny, match_prefix=self.prefix_deny)
        self.step.genStep("Config rule %s, match criteria: src proto-%s, prefix-%s, set action: %s on the route map %s." % (self.prio2, self.src_proto, self.prefix_allow, self.set_action_permit, self.default_seg_subsh_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_subsh_out_rtmap, self.map_type_subsh_out, self.prio2, self.src_proto, action=self.set_action_permit, match_prefix=self.prefix_allow)
        
        time.sleep(45)
        spa_sdwan_rts_def_segment_data = self.getSpSdwanRoutes(self.ecva, self.ecvb['name'], self.default_segment, full_details=True)
        self.step.genInfo("SD-WAN routes on %s on % are: %s" % (self.ecva['name'], self.default_segment, str(spa_sdwan_rts_def_segment_data)))
        subnets = [x['subnet'] for x in spa_sdwan_rts_def_segment_data]

        self.step.genStep("Verify the prefixes %s present in SDWAN routes on the %s." % (self.exp_prefixes, self.ecva['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))
        self.step.genStep("Verify the prefixes %s not present in SDWAN routes on the %s." % (self.unexp_prefixes, self.ecva['name']))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s on the %s." % (self.exp_prefixes, self.metric, self.ecva['name']))
        sdwan_rts_with_exp_prefix_and_metric = [x for x in spa_sdwan_rts_def_segment_data if x['subnet'] in self.exp_prefixes and str(x['metric']) == self.metric]
        assert_equal(len(sdwan_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep("Restore the routemap: %s on the appliance %s." % (self.default_seg_subsh_out_rtmap, self.ecvb['name']))
            appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.org_subsh_outbound_rtmap, self.ecvb)
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

