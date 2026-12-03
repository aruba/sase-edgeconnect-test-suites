import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_Best_Route_TC2
]
class Test_BGP3_Best_Route_TC2(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47434: BGP3 Best Route Test Case 2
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
                    [self.vr4_g1, 100, 'enable', 0, 'branch-transit', 47, self.peer_pwd, 'enable', 100, 0, 30, 90, 30],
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
            '1': {
                'asn': 100,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 30,
                'neighbor': [
                    [self.dc_lan1, 100, self.peer_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 30]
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
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        self.tunnels_count = [1, 1]

        self.vr_and_sp_setup = 0
        self.vr_and_sp_reset = 0

    def modifyBGPConfig(self):
        self.step.genStep("Kill reachability to VR3 (admin down bgp; admin down VR3 link, etc)")
        self.spsessions[0].execute('bgp neighbor %s disable' % self.vr3_g1)
        self.spsessions[0].execute('wr m')
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def verifyBGPBehavior(self):
        self.step.genStep("Expected route X: %s" % self.sp_x_route)

        self.step.genStep("Verify second best route from VR4 is installed with Metric of 30,")
        self.step.genStep("and subnet share immediately to Site2-ECV.")
        self.step.genStep("In Site2-ECV route table, second best route with metric of 30 should be installed.")

        self.step.genStep("DC-ECV Route table")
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
        if self.sp_version.startswith('8.1.7'):
            assert_equal(len(matched_route), 2)
            for num, sn in enumerate(matched_route):
                if self.vr4_g1 in sn[-2]:
                    self.step.genStep("Route X: Metric:30; type: local iBGP peer VR4")
                    assert_equal(int(sn[2]), 30)
                elif self.s2_wan0 in sn[-2]:
                    self.step.genStep("Route X: Metric:25; type: Subnet Shared from Site2-ECV(BGP-Branch)")
                    assert_equal(int(sn[1]), 25)
        else:
            assert_equal(len(matched_route), 2)
            for num, sn in enumerate(matched_route):
                if self.vr4_g1 in sn[-2]:
                    self.step.genStep("Route X: Metric:30 (AD:20); type: local iBGP peer VR4")
                    assert_equal(int(sn[2]), 30)
                elif self.s2_wan0 in sn[-2]:
                    self.step.genStep("Route X: Metric:25 (AD:20); type: SP: Site2-ECV(EBGP)")
                    assert_equal(int(sn[1]), 25)

        self.step.genStep("Site2-ECV Route table")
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
        if self.sp_version.startswith('8.1.7'):
            assert_equal(len(matched_route2), 1)
            for num, sn in enumerate(matched_route2):
                if self.vr8_g1 in sn[-2]:
                    self.step.genStep("Route X: Metric:25; type: local eBGP peer VR8")
                    assert_equal(int(sn[2]), 25)
                elif self.dc_wan0 in sn[-2]:
                    self.step.genStep("Route X: Metric:30; type: Subnet Shared from DC-ECV(BGP-Transit)")
                    assert_equal(int(sn[1]), 30)
        else:
            assert_equal(len(matched_route2), 2)
            for num, sn in enumerate(matched_route2):
                if self.vr8_g1 in sn[-2]:
                    self.step.genStep("Route X: Metric:25 (AD:25); type: local eBGP peer VR8")
                    assert_equal(int(sn[2]), 25)
                elif self.dc_wan0 in sn[-2]:
                    self.step.genStep("Route X: Metric:30 (AD:20); type: SP: DC-ECV(IBGP)")
                    assert_equal(int(sn[1]), 30)

    def test_BGP3_Best_Route_TC2(self):
        self.systemVxoaBGPPhaseThreeTemp()