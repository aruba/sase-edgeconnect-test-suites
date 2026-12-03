import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_46_bgp_outbound_map_src_proto_sd_wan_local_set_bgp_comm_append_red_segment
]
class Test46BgpOutboundMapSrcProtoSdwanLocalSetBgpCommAppendRedSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63407: Config BGP outbound route map match src protocol SDWAN local/static, bgp communities with append and verify it works fine in red segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  BGP configured between lan1 & vr4 on the Red Segment
                                                 Enabled 'Tag BGP communities to routes' and added communities '4100:4200,4300:4400,4500:4600' on Red segment.
    ECVA configuration done in setup testcase: Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on Red segment.                                            
    Use match criteria: source Protocol: SDWAN (Local/Static), prefix: <redacted-ip>/16, set actions: bgp community: 5000:5100, append, set metric: 20
    Verify appliance redistributes routes from <redacted-ip>/16 to <redacted-ip>/24 with metric of "20" and 
    with bgp community 5000:5100 appended to the existing community 4100:4200,4300:4400,4500:4600 to it's peer VR4.

    author: npadala
    Feature: BGP, sd-wan, sdwan, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][1]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.metric = '20'
        self.bgp_comm = '5000:5100'
        self.bgp_comm_action = self.drive_data['set_bgp_comm_actions'][0]
        self.ecvb_red_seg_existing_bgp_comm = ' '.join(self.drive_data["ecvb_red_seg_bgp_local_comm"])
        self.match_prefix = self.ecva_red_seg_static_prefixes[0]
        self.exp_prefixes = self.ecva_red_seg_static_prefixes[:]
        self.vr4 = createSpecificVRInfo([self.tb_vrs[3]])[0]

    def test_46_BgpOutboundMapSrcProtoSdwanLocalSetBgpCommAppendRedSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set bgp commu: %s, bgp comm action: %s, metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.bgp_comm, self.bgp_comm_action, self.metric, self.red_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.red_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, set_bgp_community=self.bgp_comm,
                                    set_bgp_comm_action=self.bgp_comm_action, match_prefix=self.match_prefix)
        time.sleep(30)
        vr4_bgp_rts_data = self.getVrBgpRoutes(self.vr4['vr_sess'], full_details=True, community=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr4['name'], str(vr4_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr4_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr4['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s, bgp comm %s appended to the existing comm %s on the %s." % (self.exp_prefixes, self.metric, self.bgp_comm, self.ecvb_red_seg_existing_bgp_comm, self.vr4['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr4_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric and self.bgp_comm in x['community'] and self.ecvb_red_seg_existing_bgp_comm in x['community']]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr4])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

