import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_BGP_OSPF_Route_Redistribute_TC5
]
class Test_BGP3_BGP_OSPF_Route_Redistribute_TC5(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47543: BGP3 BGP OSPF Route Redistribution Test Case 5 - Redistribute Ecorg peers routes routes to OSPF
                with Metric Type E1
    author: jhuang
    """
    def init(self):
        self.sp_names = ['DC-ECV', 'Site2-ECV']
        self.vr_names = ['VR3-DC', 'VR4-DC', 'VR8-Site2']
        self.vr_x_route = (lab_credentials.get('ip_2963'))
        self.sp_x_route = '%s/16' % self.vr_x_route
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 100, self.dc_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr3_g1, 103, 'enable', 0, 'branch', 511, self.peer_pwd, 'enable', 100, 0, 30, 90, 20]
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
                'adv_bgp_to_ospf': ['disable', 2, 33, 8840],
                'adv_sp_to_ospf': ['enable', 1, 44, 8841],
                'adv_local_to_ospf': ['disable', 2, 55, 8842],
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
                    ['static', 66, 8231]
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

    def verifyOSPFAdvertise(self):
        self.step.genStep("Configure a local routes in remote appliance with 'Advertise to Ecorg Peers' enable")
        ospf_adv_routes = self.BGPCli.getOSPFExportSubnet(0, self.spsessions[0], self.vr4_g1, 0, 1, 0)
        self.step.genInfo("ospf_adv_routes: %s" % ospf_adv_routes)
        assert_true((lab_credentials.get('ip_0169') + '/32') in ospf_adv_routes['sps'])

        self.step.genStep("Verify Redistribute Ecorg peers routes to OSPF")
        vr4_subnet = getVRRoutes(self.vrs[1]['vr_sess'], loops=6)
        ret = self.BGPCli.verifySubnetExported(ospf_adv_routes['sps'], vr4_subnet)
        assert_true(ret)

        self.step.genStep("Verify Redistribute local routes to OSPF with Metric Type E1")
        ret1 = self.vrs[1]['vr_sess'].execute(("show ip route | include " + lab_credentials.get('ip_0169')))
        self.step.genInfo(ret1)
        assert_true('E1' in str(ret1) and '/45' in str(ret1))
        self.step.genStep("Verify BGP routes were redistributed with with metric 45, and Tag 8841")
        ret2 = self.vrs[1]['vr_sess'].execute(("show ip route " + lab_credentials.get('ip_0169')))
        self.step.genInfo(ret2)
        assert_true('metric 45' in str(ret2))
        assert_true('Tag 8841' in str(ret2))

    def test_BGP3_BGP_OSPF_Route_Redistribute_TC5(self):
        self.systemVxoaBGPPhaseThreeTemp()