import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_43_bgp_outbound_map_src_proto_local_set_bgp_comm_append_default_segment
]
class Test43BgpOutboundMapSrcProtoLocalSetBgpCommAppendDefaultSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63404: Config BGP outbound route map match src protocol local/static, bgp communities with append and verify it works fine in default segment.
    Testbed: SQA_Auto_VRF6
    ECVB configurations done in setup testcase:  BGP configured between wan2 & vr7 on the Default Segment
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on ECVB default segment.
                                                 Enabled 'Tag BGP communities to routes' and added communities '3100:3200,3300:3400,3500:3600' on default segment.
    Use match criteria: source Protocol: Local/Static, prefix: <redacted-ip>/16, set actions: bgp community: 500:600, append, set metric: 50
    Verify appliance redistributes routes from <redacted-ip>/16 to <redacted-ip>/24 with metric of "50" and 
    with bgp community 500:600 appended to the existing community 3100:3200,3300:3400,3500:3600 to it's peer VR7.

    author: npadala
    Feature: BGP, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][0]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_out = self.drive_data["map_type"][3]
        self.metric = '50'
        self.bgp_comm = '500:600'
        self.bgp_comm_action = self.drive_data['set_bgp_comm_actions'][0]
        self.ecvb_def_seg_existing_bgp_comm = ' '.join(self.drive_data["ecvb_def_seg_bgp_local_comm"])
        self.match_prefix = self.ecvb_def_seg_static_prefixes[0]
        self.exp_prefixes = self.ecvb_def_seg_static_prefixes[:]
        self.vr7 = createSpecificVRInfo([self.tb_vrs[6]])[0]

    def test_43_BgpOutboundMapSrcProtoLocalSetBgpCommAppendDefaultSegment(self):
        self.step.genStep("Config match criteria: src proto - %s, prefix - %s, set bgp commu: %s, bgp comm action: %s, metric: %s on the route map %s." % (self.src_proto, self.match_prefix, self.bgp_comm, self.bgp_comm_action, self.metric, self.default_seg_bgp_out_rtmap))
        self.add_redistribution_map(self.ecvb, self.default_seg_bgp_out_rtmap, self.map_type_bgp_out, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, set_bgp_community=self.bgp_comm,
                                    set_bgp_comm_action=self.bgp_comm_action, match_prefix=self.match_prefix)
        time.sleep(30)
        vr7_bgp_rts_data = self.getVrBgpRoutes(self.vr7['vr_sess'], full_details=True, community=True)
        self.step.genInfo("BGP routes on %s are: %s" % (self.vr7['name'], str(vr7_bgp_rts_data)))
        subnets = [x['prefix'] for x in vr7_bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the %s." % (self.exp_prefixes, self.vr7['name']))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s, bgp comm %s appended to the existing comm %s on the %s." % (self.exp_prefixes, self.metric, self.bgp_comm, self.ecvb_def_seg_existing_bgp_comm, self.vr7['name']))
        bgp_rts_with_exp_prefix_and_metric = [x for x in vr7_bgp_rts_data if x['prefix'] in self.exp_prefixes and x['metric'] == self.metric and self.bgp_comm in x['community'] and self.ecvb_def_seg_existing_bgp_comm in x['community']]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep('Close VRs.')
            clearAllVRInfo([self.vr7])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

