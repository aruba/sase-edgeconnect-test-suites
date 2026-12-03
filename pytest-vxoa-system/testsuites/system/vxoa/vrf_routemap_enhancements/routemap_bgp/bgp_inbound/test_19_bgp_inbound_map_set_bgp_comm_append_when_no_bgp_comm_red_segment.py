import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_routemap_enhancements_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_enhancements,
    pytest.mark.systemtest_vxoa_routemap_enhancements_bgp,
    pytest.mark.test_19_bgp_inbound_map_set_bgp_comm_append_when_no_bgp_comm_red_segment
]
class Test19BgpInboundMapSetBgpCommAppendWhenNoBgpCommRedSegment(SystemVxoaRoutemapEnhancementsTemp, TestCase):
    """
    VXOA-63359: Config BGP inbound route map match src protocol bgp, set bgp communities with append and verify it works fine in red segment.
    Testbed: SQA_Auto_VRF6
    ECVA configurations done in setup testcase:  BGP configured between lan1 & vr1 on the red Segment
                                                 Configured static prefixes from <redacted-ip>/16 to <redacted-ip>/24 on VR1.
                                                 BGP community is not configured to the static routes on VR1.
    Use match criteria: prefix: <redacted-ip>/16 le 20, src protocol: bgp, set actions: bgp community: 500:600, append, set metric: 50
    Verify appliance only installs routes from <redacted-ip>/16 to <redacted-ip>/20 with metric of "50" and with bgp community 500:600.

    author: npadala
    Feature: BGP, Rtmap, Routemap, Route map, Route redistribution map
    supported version: <redacted-ip> and above
    """

    def init(self):
        self.prio = self.drive_data["prio"][0]
        self.src_proto = self.drive_data["src_proto"][3]
        self.set_action = self.drive_data["set_action"][0]
        self.map_type_bgp_in = self.drive_data["map_type"][2]
        self.metric = '50'
        self.bgp_comm = '500:600'
        self.bgp_comm_action = self.drive_data['set_bgp_comm_actions'][0]
        self.tga2_eth1 = self.tb_params['tga2-eth1']
        # Allowing tga2 eth1 route subnet to allow other static routes which are having tgb2 eth1 as their nexthop, please check the comments in VXOA-62290 for more details.
        self.match_prefix = self.vr1_prefixes[0] + ' le 20 | ' + '.'.join(self.tga2_eth1.split('.')[:3]) + '.0/24'
        self.exp_prefixes = self.vr1_prefixes[:5]
        self.unexp_prefixes = self.vr1_prefixes[5:]


    def test_19_BgpInboundMapSetBgpCommAppendWhenNoBgpCommRedSegment(self):
        self.step.genStep("Config match criteria: prefix %s, set metric: %s, set bgp comm: %s, bgp comm action: %s on the route map %s." % (self.match_prefix, self.metric, self.bgp_comm, self.bgp_comm_action, self.red_seg_bgp_in_rtmap))
        self.add_redistribution_map(self.ecva, self.red_seg_bgp_in_rtmap, self.map_type_bgp_in, self.prio, self.src_proto,
                                    action=self.set_action, set_bgp_med=self.metric, set_bgp_community=self.bgp_comm,
                                    set_bgp_comm_action=self.bgp_comm_action, match_prefix=self.match_prefix)
        time.sleep(10)
        bgp_rts_data = self.getSpBgpRoutes(self.ecva, self.red_segment, full_details=True)
        self.step.genInfo("BGP routes on %s on %s segment are: %s" % (self.ecva['name'], self.red_segment, str(bgp_rts_data)))
        subnets = [x['subnet'] for x in bgp_rts_data]

        self.step.genStep("Verify the prefixes %s present in BGP routes on the appliance %s %s segment." % (self.exp_prefixes, self.ecva['name'], self.red_segment))
        assert_true(all([True if x in subnets else False for x in self.exp_prefixes]))

        self.step.genStep("Verify the prefixes %s not present in BGP routes on the appliance %s %s segment." % (self.unexp_prefixes, self.ecva['name'], self.red_segment))
        assert_true(all([True if x not in subnets else False for x in self.unexp_prefixes]))

        self.step.genStep("Verify the prefixes %s have the metric %s, bgp comm %s on the appliance %s %s segment." % (self.exp_prefixes, self.metric, self.bgp_comm, self.ecva['name'], self.red_segment))
        bgp_rts_with_exp_prefix_and_metric = [x for x in bgp_rts_data if x['subnet'] in self.exp_prefixes and x['metric'] == int(self.metric) and self.bgp_comm == x['community']]
        assert_equal(len(bgp_rts_with_exp_prefix_and_metric), len(self.exp_prefixes))

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

