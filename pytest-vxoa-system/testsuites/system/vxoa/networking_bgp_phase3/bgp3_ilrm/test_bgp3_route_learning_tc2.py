import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_Route_Learning_TC2
]
class Test_BGP3_Route_Learning_TC2(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47617: BGP3 Route Learning Test Case 2 -
                Remove the community and verify appliance remove community for learned route locally & remotely.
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
                    ['HJR', '1:301 2:401', '', 100, 20]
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
        #sp_subnet = self.BGPCli.getMaxSubnet(self.spsessions[sp], 'bgp')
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
        self.step.genStep("Verify BGP-Learned routes from VR3 show communities on local and remote appliances")
        self.__verifyCommunity(0, (lab_credentials.get('ip_2454') + '/32'), '1:301,2:401')
        self.__verifyCommunity(1, (lab_credentials.get('ip_2454') + '/32'), '1:301,2:401', 1)

        self.step.genStep("Remove community from VR3")
        self.vrs[0]['vr_sess'].execute(" ")
        self.vrs[0]['vr_sess'].execute("conf t")
        self.vrs[0]['vr_sess'].execute("route-map HJR permit 10")
        self.vrs[0]['vr_sess'].execute("no set community %s" % self.bgp_on_vr['0']['route-map'][0][2])
        self.vrs[0]['vr_sess'].execute("exit")
        self.vrs[0]['vr_sess'].execute("router bgp 103")
        self.vrs[0]['vr_sess'].execute(("no neighbor " + lab_credentials.get('ip_0900') + " send-community"))
        self.vrs[0]['vr_sess'].execute("end")
        self.vrs[0]['vr_sess'].execute("write mem")
        #self.vrs[0]['vr_sess'].execute("clear ip bgp <redacted-ip>")
        self.step.genStep("Sleep 60 seconds")
        time.sleep(60)

        self.step.genStep("Verify BGP-Learned routes from VR3 show NO communities on local and remote appliances")
        self.__verifyCommunity(0, (lab_credentials.get('ip_2454') + '/32'), 'N/A')
        self.__verifyCommunity(1, (lab_credentials.get('ip_2454') + '/32'), 'N/A', 1)

        self.step.genStep("Verify BGP-Learned routes from VR4 show communities on local and remote appliances")
        self.__verifyCommunity(0, (lab_credentials.get('ip_2484') + '/32'), '1:11,2:22,3:32,4:44')
        self.__verifyCommunity(1, (lab_credentials.get('ip_2484') + '/32'), '1:11,2:22,3:32,4:44', 1)

    def after(self):
        configVRRoutes(self.vrs[0]['vr_sess'], (lab_credentials.get('ip_2454')), (lab_credentials.get('ip_0895')), do_remove='remove')
        configVRRoutes(self.vrs[1]['vr_sess'], (lab_credentials.get('ip_2484')), (lab_credentials.get('ip_0904')), do_remove='remove')

    def test_BGP3_Route_Learning_TC2(self):
        self.systemVxoaBGPPhaseThreeTemp()