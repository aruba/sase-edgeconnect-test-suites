import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_Route_Learning_TC1
]
class Test_BGP3_Route_Learning_TC1(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47616: BGP3 Route Learning Test Case 1 - Config communities and
                Verify routes learned from BGP peers shows appropriate communities.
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
                    [self.vr4_g1, 104, 'enable', 0, 'branch-transit', 431, self.peer_pwd, 'enable', 100, 0, 30, 90, 30],
                    [self.vr2_g2, 102, 'enable', 0, 'pe-router', 141, self.peer_pwd, 'enable', 100, 0, 30, 90, 40]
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
                'asn': 103,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 20,
                'neighbor': [
                    [self.dc_lan0, 100, self.peer_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '1:101 2:201 3:301 4:401 5:501 6:601 7:701 8:801 9:901', '', 100, 20]
                ],
                'subnet': self.vr_x_route
            },
            '1': {
                'asn': 104,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 30,
                'neighbor': [
                    [self.dc_lan1, 100, self.peer_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '1:11 2:22 3:32 4:44', '', 100, 30]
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
                    ['HJR', '102', '', 100, 40]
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
                    ['HJR', '208', '', 100, 25]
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
        self.vr_and_sp_setup = 1
        self.vr_and_sp_reset = 1

    def before(self):
        configVRRoutes(self.vrs[0]['vr_sess'], (lab_credentials.get('ip_2454')), (lab_credentials.get('ip_0895')))
        configVRRoutes(self.vrs[1]['vr_sess'], (lab_credentials.get('ip_2484')), (lab_credentials.get('ip_0904')))

    def __verifyCommunity(self, sp=0, exp_route='', exp_comm='', is_remote_sp=0):
        self.step.genStep("Run 'sh subnet' to verify community info on appliance %s" % self.sp_names[sp])
        self.step.genStep("We should see expected community %s for BGP-Learned routes %s" % (exp_comm, exp_route))
        self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[sp], self.tunnels[sp][0])
        applianceCliToShell(self.spsessions[sp])
        for num in range(1, 20):
            exp_route_cnt = self.spsessions[sp].execute("sc sh subnet bgp | grep %s | wc -l" % exp_route, timeout=60)
            if int(exp_route_cnt) >= 1:
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[sp])
        output = self.spsessions[sp].execute('show subnet bgp', timeout=60)
        sp_subnet = output.split("\r\n")
        act_community = ''
        for i, row in enumerate(sp_subnet):
            subnet = row.strip().split(' ')
            sn = [_f for _f in subnet if _f]
            is_subnet = True if sn[0][:1].isdigit() else False
            if is_subnet:
                if str(sn[0]) == exp_route:
                    self.step.genInfo("Found BGP-Learned route: %s" % sn)
                    act_community = sn[4] if is_remote_sp == 1 else sn[5]
                    break
        self.step.genInfo("act community: %s" % act_community)
        self.step.genInfo("exp community: %s" % exp_comm)
        assert_equal(act_community, exp_comm)

    def verifyBGPAdvertise(self):
        beyond_8194 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0359')))
        if beyond_8194:
            exp_comm = '1:101,2:201,3:301,4:401,5:501,6:601,7:701,8:801,9:901'
        else:
            exp_comm = '1:101,2:201,3:301,4:401,5:501,6:601,7:701,8:801'
        self.step.genStep("Verify routes learned from BGP peers shows appropriate communities on DC-ECV ")
        self.__verifyCommunity(0, (lab_credentials.get('ip_2454') + '/32'), exp_comm)
        self.__verifyCommunity(0, (lab_credentials.get('ip_2484') + '/32'), '1:11,2:22,3:32,4:44')

        self.step.genStep("Verify routes learned from BGP peers shows appropriate communities on Site2-ECV")
        self.__verifyCommunity(1, (lab_credentials.get('ip_2454') + '/32'), exp_comm, 1)
        self.__verifyCommunity(1, (lab_credentials.get('ip_2484') + '/32'), '1:11,2:22,3:32,4:44', 1)

    def after(self):
        configVRRoutes(self.vrs[0]['vr_sess'], (lab_credentials.get('ip_2454')), (lab_credentials.get('ip_0895')), do_remove='remove')
        configVRRoutes(self.vrs[1]['vr_sess'], (lab_credentials.get('ip_2484')), (lab_credentials.get('ip_0904')), do_remove='remove')

    def test_BGP3_Route_Learning_TC1(self):
        self.systemVxoaBGPPhaseThreeTemp()