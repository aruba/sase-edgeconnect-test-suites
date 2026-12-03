import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_53_bgp_outbound_map_src_proto_sd_wan_ospf_set_bgp_comm_override_red_segment
]
class Test53BgpOutboundMapSrcProtoSdwanOspfSetBgpCommOverrideRedSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63414: Config BGP outbound route map match src protocol SDWAN OSPF, bgp communities with override and verify it works fine in red segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  OSPF is configured between lan2 & vr5 on the Red Segment
                                                 Static routes from <redacted-ip>/16 to <redacted-ip>/24 are configured on VR5.
                                                 ECVB learnt the routes from <redacted-ip>/16 to <redacted-ip>/24 via OSPF.    
                                                 Enabled 'Tag BGP communities to routes' and added communities '4100:4200,4300:4400,4500:4600' on Red segment.
    ECVA configuration done in setup testcase: BGP is configured between lan1 & vr1.
                                               ECVA learnt the OSPF routes from <redacted-ip>/16 to <redacted-ip>/24 with communities '4100:4200,4300:4400,4500:4600' via SD-WAN.
    
    On ECVA Use match criteria: source Protocol: SD-WAN (OSPF), prefix: <redacted-ip>/16, set actions: bgp community: 8900:9000, override, set metric: 60
    Verify ECVA redistributes SD-WAN OSPF routes from <redacted-ip>/16 to <redacted-ip>/24 to it's peer VR1 with metric of "60"
    and with bgp community 8900:9000 by overriding the existing community 4100:4200,4300:4400,4500:4600.

    author: npadala
    Feature: BGP, sd-wan, sdwan, OSPF, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][4]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.metric = '60'
        self.bgp_comm = '8900:9000'
        self.bgp_comm_action = self.drive_data['set_bgp_comm_actions'][1]
        self.ecvb_red_seg_existing_bgp_comm = ' '.join(self.drive_data["ecvb_red_seg_bgp_local_comm"])
        self.match_prefix = self.vr5_prefixes[0]
        self.exp_prefixes = self.vr5_prefixes[:]
        self.vr1 = createSpecificVRInfo([self.tb_vrs[0]])[0]

    def test_53_BgpOutboundMapSrcProtoSdwanOspfSetBgpCommOverrideRedSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set bgp commu: %s, bgp comm action: %s, metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.bgp_comm, self.bgp_comm_action, self.metric, self.red_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecva, self.red_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, set_bgp_community=self.bgp_comm,
                                    set_bgp_comm_action=self.bgp_comm_action, match_prefix=self.match_prefix)
        time.sleep(30)
        vr1_bgp_rts_data = self.getVrBgpRoutes(self.vr1['vr_sess'], full_details=True, community=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr1['name'], str(vr1_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr1_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr1['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s, bgp comm %s override the existing comm %s on the %s." % (self.exp_prefixes, self.metric, self.bgp_comm, self.ecvb_red_seg_existing_bgp_comm, self.vr1['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr1_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric and self.bgp_comm == x['community']]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr1])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

