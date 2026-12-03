import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_Best_Route_TC9
]
class Test_BGP3_Best_Route_TC9(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-49455: BGP3 Best Route Test Case 9 - Edit static route X on SP1 to disable 'Advertise to SP peers' flag,
                verify route learned and advertised
    author: jhuang
    """
    def init(self):
        self.sp_names = ['DC-ECV', 'Site2-ECV']
        self.vr_names = ['VR3-DC', 'VR4-DC', 'VR2-DC', 'VR8-Site2']
        self.vr_x_route = (lab_credentials.get('ip_2963'))
        self.sp_x_route = '%s/16' % self.vr_x_route
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 100, self.dc_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr3_g1, 100, 'enable', 0, 'branch', 127, self.peer_pwd, 'enable', 100, 0, 30, 90, 20],
                    [self.vr2_g2, 102, 'enable', 0, 'pe-router', 13, self.peer_pwd, 'enable', 100, 0, 30, 90, 40]
                ],
                'subnet': [(lab_credentials.get('ip_0047') + '/32')]
            },
            '1': {
                'config': ['enable', 200, self.s2_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr8_g1, 208, 'enable', 0, 'branch', 127, self.peer_pwd, 'enable', 100, 0, 30, 90, 25]
                ],
                'subnet': [(lab_credentials.get('ip_0169') + '/32')]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': 100,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 20,
                'neighbor': [
                    [self.dc_lan0, 100, self.peer_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 20]
                ],
                'subnet': self.vr_x_route
            },
            '2': {
                'asn': 102,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 40,
                'neighbor': [
                    [self.dc_wan1, 100, self.peer_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 40]
                ],
                'subnet': self.vr_x_route
            },
            '3': {
                'asn': 208,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 25,
                'neighbor': [
                    [self.s2_lan0, 200, self.peer_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 25]
                ],
                'subnet': self.vr_x_route
            }
        }
        self.ospf_on_sp = {
            '0': {
                'ospf': 'enable',
                'router_id': self.dc_lan1,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 2, 60, 8860],
                'adv_sp_to_ospf': ['enable', 2, 61, 8861],
                'adv_local_to_ospf': ['enable', 2, 62, 8862],
                'interfaces': [
                    ['lan1', (lab_credentials.get('ip_0004')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            }
        }
        self.ospf_on_vr = {
            '1': {
                'process_id': 10,
                'router_id': self.vr4_g1,
                'redistribute': [
                    ['static', 15, 8830]
                ],
                'auth': [
                    [10, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_0906')), ('255.255.255.0'), 10]
                ],
                'subnet': self.vr_x_route
            }
        }
        self.ospf_setup = 1
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]

        self.vr_and_sp_setup = 1
        self.vr_and_sp_reset = 1

    def verifyBGPBehavior(self):
        self.step.genStep("Config static route X on SP1 with Metric 50, but disable 'Advertise to SP peer'")
        if self.bgp_phase == 0:
            self.spsessions[0].execute('no subnet %s' % self.sp_x_route)
            time.sleep(2)
            self.spsessions[0].execute('subnet %s advertize disable' % self.sp_x_route)
        else:
            if self.is_821x:
                sn_cmd = "subnet %s nexthop %s" % (self.sp_x_route, self.vr3_g1)
                self.spsessions[0].execute('no %s' % sn_cmd)
                time.sleep(2)
                self.spsessions[0].execute(sn_cmd)

                ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
                self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
                ret_ss_out['custom_rtmap_to_subsh']['prio']['1'] = {
                    "match": {
                        "prefix": (lab_credentials.get('ip_2963') + "/16"),
                        "src_proto": "local"
                    },
                    "self": 1,
                    "comment": "",
                    "enabled": True,
                    "gms_marked": False,
                    "set": {
                        "action": "deny"
                    }
                }
                res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
                self.step.genInfo("res_ss_out: %s" % res_ss_out)
            else:
                sn_cmd = "subnet %s nexthop %s" % (self.sp_x_route, self.vr3_g1)
                self.spsessions[0].execute('no %s' % sn_cmd)
                time.sleep(2)
                self.spsessions[0].execute('%s advertize disable' % sn_cmd)
                if not self.beyond_8173:
                    self.spsessions[0].execute('%s advertize-routing enable' % sn_cmd)
                else:
                    self.spsessions[0].execute('%s advertize-bgp enable' % sn_cmd)
                self.spsessions[0].execute('%s advertize-ospf enable' % sn_cmd)
                self.spsessions[0].execute('%s dir any' % sn_cmd)
        self.spsessions[0].execute('wr m')

        self.step.genStep("Sleep 60 seconds")
        time.sleep(60)

        self.step.genStep("Expected route X: %s" % self.sp_x_route)

        self.step.genStep("DC-ECV Route table should have four copies of route X:")
        self.step.genStep("1. local/static route X with metric 50")
        self.step.genStep("2. ibgp learned X from VR3(ibgp-branch) with metric 20")
        self.step.genStep("3. ospf learned X from VR4(ospf) with metric 15")
        self.step.genStep("4. subnet shared X from Site2-ECV with metric 25")

        sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[0])
        matched_route = []
        for i, row in enumerate(sp_subnet):
            subnet = row.strip().split(' ') if self.beyond_817 else row.strip().split(':')
            sn = [_f for _f in subnet if _f]
            is_subnet = True if sn[0][:1].isdigit() else False
            if is_subnet:
                if sn[0] == self.sp_x_route:
                    self.step.genInfo("Found matched route: %s" % sn)
                    matched_route.append(sn)
        self.step.genInfo("Total matched routes: %s" % matched_route)
        assert_equal(len(matched_route), 4)
        for num, sn in enumerate(matched_route):
            if 'LOCAL' in sn[-1]:
                self.step.genStep("Route X: Metric:50 (AD:1); type: local/static configured")
                assert_equal(int(sn[2]), 50)
            elif self.vr3_g1 in sn[-2]:
                self.step.genStep("Route X: Metric:20 (AD:20); type: local iBGP peer VR3")
                assert_equal(int(sn[2]), 20)
            elif self.vr4_g1 in sn[-2]:
                self.step.genStep("Route X: Metric:15 (AD:20); type: local OSPF peer VR4")
                assert_equal(int(sn[2]), 15)
            elif self.s2_wan0 in sn[-2]:
                self.step.genStep("Route X: Metric:25 (AD:20); type: SP: Site2-ECV(EBGP)")
                assert_equal(int(sn[1]), 25)

        self.step.genStep("Since SP1 local route is preferred, it should not advertise any route X to SP2")

        self.step.genStep("Site2-ECV Route table should have one copy of route X:")
        self.step.genStep("1. ebgp learned from local ebgp branch VR8 with metric 25(AD:25).")

        sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[1])
        matched_route2 = []
        for i, row in enumerate(sp_subnet):
            subnet = row.strip().split(' ') if self.beyond_817 else row.strip().split(':')
            sn = [_f for _f in subnet if _f]
            is_subnet = True if sn[0][:1].isdigit() else False
            if is_subnet:
                if sn[0] == self.sp_x_route:
                    self.step.genInfo("Found matched route: %s" % sn)
                    matched_route2.append(sn)
        self.step.genInfo("Total matched routes: %s" % matched_route2)
        assert_equal(len(matched_route2), 1)
        for num, sn in enumerate(matched_route2):
            if self.vr8_g1 in sn[-2]:
                self.step.genStep("Route X: Metric:25 (AD:25); type: local eBGP peer VR8")
                assert_equal(int(sn[2]), 25)

    def after(self):
        if self.is_821x:
            ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
            self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
            ret_ss_out['custom_rtmap_to_subsh']['prio'].pop('1')
            res_ss_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
            self.step.genInfo("res_ss_out: %s" % res_ss_out)
        self.step.genStep("Remove static route %s from %s" % (self.sp_x_route, self.sp_names[0]))
        self.spsessions[0].execute('no subnet %s' % self.sp_x_route)
        self.spsessions[0].execute('no subnet %s nexthop %s' % (self.sp_x_route, self.vr3_g1))
        self.spsessions[0].execute('wr m')
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def test_BGP3_Best_Route_TC9(self):
        self.systemVxoaBGPPhaseThreeTemp()