import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_local_asn,
    pytest.mark.Test_BGP_Local_ASN_TC_07
]
class Test_BGP_Local_ASN_TC_07(SystemVxoaBGPLocalASNTemp, TestCase):
    """
    VXOA-50331: BGP Local ASN - TC7: Enable Include BGP local ASN
                and configure two appliances (local and remote) in same BGP AS
                and verify each appliances includes their ASN during subnet share all routes;
    author: jhuang
    """

    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva', 'sqabgp3-ecvc']
        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4', 'sqabgp3-VR7', 'sqabgp3-VR8',
                         'sqabgp3-VR9']
        # BGP on SP
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 100, self.ecva_wan0, 'enable', 'enable', 0],
                'neighbor': [
                    [self.vr1_g2, 100, 'enable', 0, 'pe-router', 141, self.nbr_pwd, 'enable', 100, 0, 30, 90, 20],
                    [self.vr2_g2, 102, 'enable', 0, 'branch', 511, self.nbr_pwd, 'enable', 100, 0, 30, 90, 30],
                    [self.vr3_g1, 103, 'enable', 0, 'branch-transit', 431, self.nbr_pwd, 'enable', 100, 0, 30, 90, 40]
                ],
                'subnet': [(lab_credentials.get('ip_2441') + '/32')]
            },
            '1': {
                'config': ['enable', 100, self.ecvc_wan0, 'enable', 'enable', 0],
                'neighbor': [
                    [self.vr7_g2, 207, 'enable', 0, 'branch', 511, self.nbr_pwd, 'enable', 100, 0, 30, 90, 55],
                    [self.vr8_g2, 208, 'enable', 0, 'branch-transit', 431, self.nbr_pwd, 'enable', 100, 0, 30, 90, 66]
                ],
                'subnet': [(lab_credentials.get('ip_2443') + '/32')]
            }
        }
        # BGP on VR
        self.bgp_on_vr = {
            '0': {
                'asn': 100,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 11,
                'neighbor': [
                    [self.ecva_wan0, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 11]
                ],
                'subnet': (lab_credentials.get('ip_2691'))
            },
            '1': {
                'asn': 102,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 21,
                'neighbor': [
                    [self.ecva_wan1, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 21]
                ],
                'subnet': (lab_credentials.get('ip_2714'))
            },
            '2': {
                'asn': 103,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 31,
                'neighbor': [
                    [self.ecva_lan0, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 31]
                ],
                'subnet': (lab_credentials.get('ip_2732'))
            },
            # '3': {
            #     'asn': 104,
            #     'adv': ['static'],
            #     'local_pref': 100,
            #     'metric': 41,
            #     'neighbor': [
            #         [self.ecva_lan1, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
            #     ],
            #     'route-map': [
            #         ['HJR', '', '', 100, 41]
            #     ],
            #     'subnet': '<redacted-ip>'
            # },
            '4': {
                'asn': 207,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 71,
                'neighbor': [
                    [self.ecvc_wan0, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 71]
                ],
                'subnet': (lab_credentials.get('ip_2962'))
            },
            '5': {
                'asn': 208,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 81,
                'neighbor': [
                    [self.ecvc_wan1, 100, self.nbr_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 81]
                ],
                'subnet': (lab_credentials.get('ip_2970'))
            }
            # '6': {
            #     'asn': 209,
            #     'adv': ['static'],
            #     'local_pref': 100,
            #     'metric': 91,
            #     'neighbor': [
            #         [self.ecvc_lan0, 200, self.nbr_pwd, 60, 180, 0, 'HJR']
            #     ],
            #     'route-map': [
            #         ['HJR', '', '', 100, 91]
            #     ],
            #     'subnet': '<redacted-ip>'
            # }
        }
        # OSPF on SP
        self.ospf_on_sp = {
            '0': {
                'ospf': 'enable',
                'router_id': self.ecva_lan1,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 2, 65, 865],
                'adv_sp_to_ospf': ['enable', 2, 75, 875],
                'adv_local_to_ospf': ['enable', 2, 85, 885],
                'interfaces': [
                    ['lan1', (lab_credentials.get('ip_0004')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            },
            '1': {
                'ospf': 'enable',
                'router_id': self.ecvc_lan0,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 2, 66, 966],
                'adv_sp_to_ospf': ['enable', 2, 76, 976],
                'adv_local_to_ospf': ['enable', 2, 86, 986],
                'interfaces': [
                    ['lan0', (lab_credentials.get('ip_0005')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            }
        }
        # OSPF on VR
        self.ospf_on_vr = {
            '3': {
                'process_id': 1,
                'router_id': self.vr4_g1,
                'redistribute': [
                    ['static', 44, 844]
                ],
                'auth': [
                    [10, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_1251')), ('0.0.0.255'), 10]
                ],
                'subnet': (lab_credentials.get('ip_2449'))
            },
            '6': {
                'process_id': 1,
                'router_id': self.vr9_g1,
                'redistribute': [
                    ['static', 54, 854]
                ],
                'auth': [
                    [20, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_1265')), ('0.0.0.255'), 20]
                ],
                'subnet': (lab_credentials.get('ip_2450'))
            }
        }
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a_2_c', self.ecva_wan0, self.ecvc_wan0, 0],
            ['c_2_a', self.ecvc_wan0, self.ecva_wan0, 1]
        ]
        self.tunnels_count = [1, 1]
        # need to setup vr and sp for the first time, but no need to reset them at teardown
        self.vr_and_sp_setup = 1
        self.vr_and_sp_reset = 0
        # subnet shared matrix
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '5:55,6:666,7:7777']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['enable', '890:12345']
            }
        }

    def verifyIncludeBGPLocalASN(self):
        self.step.genStep("Verify appliance subnet share all routes with ASN to remote peers.")

        self.step.genStep("Verify on appliance: %s" % self.sp_names[0])
        exp_sess = self.spsessions[0]
        exp_asn = self.bgp_on_sp['1']['config'][1]
        exp_include = True

        local_route = (lab_credentials.get('ip_1265') + '/24')
        self.step.genStep("Local: %s" % local_route)
        ret11 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, local_route, exp_asn, exp_include)
        assert_true(ret11)

        static_route = self.bgp_on_sp['1']['subnet'][0]
        self.step.genStep("Static: %s" % static_route)
        ret22 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, static_route, exp_asn, exp_include)
        assert_true(ret22)

        bgp_route = self.bgp_on_vr['4']['subnet']
        self.step.genStep("BGP: %s" % bgp_route)
        ret33 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, bgp_route, exp_asn, exp_include)
        assert_true(ret33)

        ospf_route = self.ospf_on_vr['6']['subnet']
        self.step.genStep("OSPF: %s" % ospf_route)
        ret44 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, ospf_route, exp_asn, exp_include)
        assert_true(ret44)

        self.step.genStep("Verify on appliance: %s" % self.sp_names[1])
        exp_sess = self.spsessions[1]
        exp_asn = self.bgp_on_sp['0']['config'][1]
        exp_include = True

        local_route = (lab_credentials.get('ip_1251') + '/24')
        self.step.genStep("Local: %s" % local_route)
        ret11 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, local_route, exp_asn, exp_include)
        assert_true(ret11)

        static_route = self.bgp_on_sp['0']['subnet'][0]
        self.step.genStep("Static: %s" % static_route)
        ret22 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, static_route, exp_asn, exp_include)
        assert_true(ret22)

        bgp_route = self.bgp_on_vr['1']['subnet']
        self.step.genStep("BGP: %s" % bgp_route)
        ret33 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, bgp_route, exp_asn, exp_include)
        assert_true(ret33)

        ospf_route = self.ospf_on_vr['3']['subnet']
        self.step.genStep("OSPF: %s" % ospf_route)
        ret44 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, ospf_route, exp_asn, exp_include)
        assert_true(ret44)

    def test_BGP_Local_ASN_TC_07(self):
        self.systemVxoaBGPLocalASNTemp()
