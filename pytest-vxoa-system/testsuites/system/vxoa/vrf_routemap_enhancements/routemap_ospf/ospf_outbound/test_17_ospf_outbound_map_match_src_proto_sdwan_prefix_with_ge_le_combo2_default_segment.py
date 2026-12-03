import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_ospf,
    pytest.mark.test_17_ospf_outbound_map_match_src_proto_sdwan_prefix_with_ge_le_combo2_default_segment
]
class Test17OspfOutboundMapMatchSrcProtoSdwanPrefixWithGeLeCombo2DefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63439: Config Ospf outbound route map match prefix with ge, le combination separated by | and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  OSPF configured between lan3 & vr9 on the Default Segment
    ECVA configuration done in setup testcase:   EBGP Configured between lan1 & vr1 on the Default segment.
                                                 ECVA learned BGP routes from <redacted-ip>/16 to <redacted-ip>/24 from VR1
    Use match criteria: source Protocol: SDWAN, prefix: <redacted-ip>/16 ge 16 le 16 | <redacted-ip>/23, set metric: 65535
    Verify appliance redistributes sdwan routes <redacted-ip>/16, <redacted-ip>/23, <redacted-ip>/24 with the metric "65535" to it's peer VR9.

    author: npadala
    Feature: OSPF, BGP, SDWAN, SD-WAN, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][1]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_ospf_out = self.drive_data["map_type"][1]
        self.metric = '65535'
        self.match_prefix = self.vr1_prefixes[0] + ' ge 16 le 16 | ' + self.vr1_prefixes[7]
        self.exp_prefixes = self.vr1_prefixes[:1] + self.vr1_prefixes[7:]
        self.unexp_prefixes = self.vr1_prefixes[1:7]
        self.vr9 = createSpecificVRInfo([self.tb_vrs[8]])[0]

    def test_17_OspfOutboundMapMatchSrcProtoSdwanPrefixWithGeLeCombo2DefaultSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.metric, self.default_seg_ospf_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_ospf_out_rtmap, self.map_type_ospf_out, self.prio, self.src_proto,
                                    action=self.set_action, set_metric=self.metric, match_prefix=self.match_prefix)
        time.sleep(20)
        vr9_ospf_rts_data = self.getVrOspfRoutes(self.vr9['vr_sess'], full_details=True)
        self.step.genInfo("OSPF routes on %s are: %s" % (self.vr9['name'], str(vr9_ospf_rts_data)))
        subnets = [x['prefix'] for x in vr9_ospf_rts_data]

        self.step.genStep("Verify the prefixes %s present in OSPF routes on the %s." % (self.exp_prefixes, self.vr9['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))
        self.step.genStep("Verify the prefixes %s not present in OSPF routes on the %s." % (self.unexp_prefixes, self.vr9['name']))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s on the %s." % (self.exp_prefixes, self.metric, self.vr9['name']))
        ospf_rts_with_exp_prefix_and_metric = [x for x in vr9_ospf_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric]
        assert_equal(len(ospf_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr9])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

