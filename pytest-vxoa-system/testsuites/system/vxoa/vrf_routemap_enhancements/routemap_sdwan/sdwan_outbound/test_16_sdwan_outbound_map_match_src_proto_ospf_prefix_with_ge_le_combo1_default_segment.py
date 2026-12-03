import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_sdwan,
    pytest.mark.test_16_sdwan_outbound_map_match_src_proto_ospf_prefix_with_ge_le_combo1_default_segment
]
class Test16SdwanOutboundMapMatchSrcProtoOspfPrefixWithGeLeCombo1DefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63458: Config SDWAN outbound route map match prefix with ge, le combination separated by | and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  OSPF is configured between lan3 and VR9 on default segment.
                                                 ECVB learns routes from <redacted-ip>/16 to <redacted-ip>/24 from it's OSPF peer VR9.
    Use match criteria: source Protocol: OSPF, prefix: <redacted-ip>/16 le 16 | <redacted-ip>/16 ge 24, set metric: 6789
    Verify appliance B redistributes routes from <redacted-ip>/16 and <redacted-ip>/24 with metric of "6789" to appliance A.

    author: npadala
    Feature: SD-WAN, Sdwan, OSPF, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][2]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_subsh_out = self.drive_data["map_type"][0]
        self.metric = '6789'
        self.match_prefix = self.vr9_prefixes[0] + ' le 16 | ' + self.vr9_prefixes[0] + ' ge 24'
        self.exp_prefixes = self.vr9_prefixes[:1] + self.vr9_prefixes[8:]
        self.unexp_prefixes = self.vr9_prefixes[1:8]


    def test_16_SdwanOutboundMapMatchSrcProtoOspfPrefixWithGeLeCombo1DefaultSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.metric, self.default_seg_subsh_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_subsh_out_rtmap, self.map_type_subsh_out, self.prio, self.src_proto,
                                    action=self.set_action, set_metric=self.metric, match_prefix=self.match_prefix)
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
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

