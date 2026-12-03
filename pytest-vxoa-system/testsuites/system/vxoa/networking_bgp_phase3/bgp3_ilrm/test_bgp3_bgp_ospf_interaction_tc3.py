import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_BGP_OSPF_Interaction_TC3
]
class Test_BGP3_BGP_OSPF_Interaction_TC3(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47496: BGP3 BGP OSPF Interaction Test Case 3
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
                    [self.vr3_g1, 103, 'enable', 0, 'branch', 511, self.peer_pwd, 'enable', 100, 0, 30, 90, 20],
                    [self.vr2_g2, 102, 'enable', 0, 'branch-transit', 431, self.peer_pwd, 'enable', 100, 0, 30, 90, 40]
                ],
                'subnet': [(lab_credentials.get('ip_0047') + '/32')]
            },
            '1': {
                'config': ['enable', 200, self.s2_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr8_g1, 208, 'enable', 0, 'branch', 511, self.peer_pwd, 'enable', 100, 0, 30, 90, 25]
                ],
                'subnet': [(lab_credentials.get('ip_0169') + '/32')]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': 103,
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
                'router_id': self.dc_wan0,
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
                    ['static', 20, 8830]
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

    def verifyBGPAdvertise(self):

        self.step.genStep("Verify BGP advertised routes to VR3")
        
        bgp_adv_to_vr3 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr3_g1)
        
        vr3_subnet = getVRRoutes(self.vrs[0]['vr_sess'], loops=3)
        ret = self.BGPCli.verifySubnetExported(bgp_adv_to_vr3, vr3_subnet)
        assert_true(ret)

        self.step.genStep("Verify BGP advertised routes to VR2")
        
        bgp_adv_to_vr2 = self.BGPCli.getExportSubnet(0, self.spsessions[0], self.vr2_g2)
        
        vr2_subnet = getVRRoutes(self.vrs[2]['vr_sess'], loops=3)
        ret = self.BGPCli.verifySubnetExported(bgp_adv_to_vr2, vr2_subnet)
        assert_true(ret)

        self.step.genStep("Verify BGP advertised routes to VR8")
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[1][0])
        bgp_adv_to_vr8 = self.BGPCli.getExportSubnet(1, self.spsessions[1], self.vr8_g1)
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[1][0])
        vr8_subnet = getVRRoutes(self.vrs[3]['vr_sess'], loops=3)
        ret = self.BGPCli.verifySubnetExported(bgp_adv_to_vr8, vr8_subnet)
        assert_true(ret)

    def verifyOSPFAdvertise(self):

        self.step.genStep("Verify OSPF advertised routes to VR4")
        
        ospf_adv_to_vr4 = self.BGPCli.getOSPFExportSubnet(0, self.spsessions[0], self.vr4_g1, 1, 1, 1)
        
        vr4_subnet = getVRRoutes(self.vrs[1]['vr_sess'], loops=3)
        if self.ospf_on_sp['0']['adv_bgp_to_ospf'] == 'enable':
            self.step.genStep("Verify Redistribute BGP routes to OSPF")
            ret = self.BGPCli.verifySubnetExported(ospf_adv_to_vr4['bgp'], vr4_subnet)
            assert_true(ret)
        if self.ospf_on_sp['0']['adv_sp_to_ospf'] == 'enable':
            self.step.genStep("Verify Redistribute Ecorg peers routes to OSPF")
            ret = self.BGPCli.verifySubnetExported(ospf_adv_to_vr4['sps'], vr4_subnet)
            assert_true(ret)
        if self.ospf_on_sp['0']['adv_local_to_ospf'] == 'enable':
            self.step.genStep("Redistribute local routes to OSPF")
            ret = self.BGPCli.verifySubnetExported(ospf_adv_to_vr4['cfg'], vr4_subnet)
            assert_true(ret)

        self.step.genStep("Verify OSPF Learned routes should be advertised to local VR3")
        vr3_subnet = getVRRoutes(self.vrs[0]['vr_sess'], loops=3)
        ret3 = self.BGPCli.verifySubnetExported(vr4_subnet['static'], vr3_subnet)
        assert_true(ret3)

        self.step.genStep("Verify OSPF Learned routes should be advertised to local VR2")
        vr2_subnet = getVRRoutes(self.vrs[2]['vr_sess'], loops=3)
        ret2 = self.BGPCli.verifySubnetExported(vr4_subnet['static'], vr2_subnet)
        assert_true(ret2)

        self.step.genStep("Verify OSPF Learned routes should be advertised to remote VR8")
        vr8_subnet = getVRRoutes(self.vrs[3]['vr_sess'], loops=3)
        ret8 = self.BGPCli.verifySubnetExported(vr4_subnet['static'], vr8_subnet)
        assert_true(ret8)

    def modifyBGPConfig(self):
        self.step.genStep("Get OSPF Learned routes & Local routes before BGP Disable")
        
        self.ospf_learned_before = self.BGPCli.getSubnet(self.spsessions[0], 'ospf')
        self.step.genInfo("ospf_learned_before: %s" % self.ospf_learned_before)
        self.local_routes_before = self.BGPCli.getSubnet(self.spsessions[0], 'configured')
        self.step.genInfo("local_routes_before: %s" % self.local_routes_before)

        self.step.genStep("Disable BGP")
        self.spsessions[0].execute('bgp disable')
        self.spsessions[0].execute('wr m')
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.step.genStep("Get OSPF Learned routes & Local routes after BGP Disable")
        
        self.ospf_learned_after = self.BGPCli.getSubnet(self.spsessions[0], 'ospf')
        self.step.genInfo("ospf_learned_after: %s" % self.ospf_learned_after)
        self.local_routes_after = self.BGPCli.getSubnet(self.spsessions[0], 'configured')
        self.step.genInfo("local_routes_after: %s" % self.local_routes_after)

        self.step.genStep("Verify BGP routes are not affected")
        sn_a = sorted(list(set(self.ospf_learned_before)))
        sn_b = sorted(list(set(self.ospf_learned_after)))
        self.step.genInfo("BGP: %s == %s" % (sn_a, sn_b))
        assert_equal(sn_a, sn_b)

        self.step.genStep("Verify Local routes are not affected")
        sn_1 = sorted(list(set(self.local_routes_before)))
        sn_2 = sorted(list(set(self.local_routes_after)))
        self.step.genInfo("CFG: %s == %s" % (sn_1, sn_2))
        assert_equal(sn_1, sn_2)

        self.step.genStep("Re-enable BGP")
        self.spsessions[0].execute('bgp enable')
        self.spsessions[0].execute('wr m')
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        self.verifyBGPStatus()

    def verifyBGPBehavior(self):
        self.step.genStep("Verify both BGP & OSPF Learned routes should subnet share to Site2-ECV")
        local_bgp_learned = self.BGPCli.getLearnedRoutes(self.spsessions[0], 'bgp', 'local_bgp')
        self.step.genInfo("Local BGP-Learned on DC-ECV: %s" % local_bgp_learned)
        local_ospf_learned = self.BGPCli.getLearnedRoutes(self.spsessions[0], 'ospf', 'local_ospf')
        self.step.genInfo("Local OSPF-Learned on DC-ECV: %s" % local_ospf_learned)
        
        s2_subnet = self.BGPCli.getSubnet(self.spsessions[1])
        self.step.genInfo("Subnet Learned on Site2-ECV: %s" % s2_subnet)
        is_local_bgp_learned_shared = True
        for sn in local_bgp_learned:
            if sn not in s2_subnet:
                is_local_bgp_learned_shared = False
                break
        assert_true(is_local_bgp_learned_shared)
        is_local_ospf_learned_shared = True
        for sn in local_ospf_learned:
            if sn not in s2_subnet:
                is_local_ospf_learned_shared = False
                break
        assert_true(is_local_ospf_learned_shared)

        self.verifyOSPFAdvertise()
        self.verifyBGPAdvertise()

    def test_BGP3_BGP_OSPF_Interaction_TC3(self):
        self.systemVxoaBGPPhaseThreeTemp()