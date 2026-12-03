import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_local_asn,
    pytest.mark.Test_BGP_Local_ASN_TC_08
]
class Test_BGP_Local_ASN_TC_08(SystemVxoaBGPLocalASNTemp, TestCase):
    """
    VXOA-50332: BGP Local ASN - TC8: Enable/Disable Include BGP local ASN, and verify appliance advertises/removes
                its local ASN when subnet share static routes to remote sp peers.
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
                    [self.vr1_g2, 100, 'enable', 0, 'branch', 141, self.nbr_pwd, 'enable', 100, 0, 30, 90, 20],
                    [self.vr2_g2, 102, 'enable', 0, 'branch', 511, self.nbr_pwd, 'enable', 100, 0, 30, 90, 30],
                    [self.vr3_g1, 103, 'enable', 0, 'branch-transit', 431, self.nbr_pwd, 'enable', 100, 0, 30, 90, 40]
                ],
                'subnet': [(lab_credentials.get('ip_2441') + '/32')]
            },
            '1': {
                'config': ['enable', 200, self.ecvc_wan0, 'enable', 'enable', 0],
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
                    [self.ecvc_wan0, 200, self.nbr_pwd, 60, 180, 0, 'HJR']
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
                    [self.ecvc_wan1, 200, self.nbr_pwd, 60, 180, 0, 'HJR']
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
        self.new_static_route = (lab_credentials.get('ip_0167') + '/24')

    def before(self):
        self.step.genStep("Add a static route [%s] on appliance %s" % (self.new_static_route, self.sp_names[0]))
        self.spsessions[0].execute('no subnet %s' % self.new_static_route)
        time.sleep(2)
        if self.is_821x:
            sub_cmd = [
                'subnet %s' % self.new_static_route,
                'rtmap custom_rtmap_to_subsh 1 comment ""',
                'rtmap custom_rtmap_to_subsh 1 enable',
                'rtmap custom_rtmap_to_subsh 1 match matchstr prefix:%s,src_proto:local' % self.new_static_route,
                'rtmap custom_rtmap_to_subsh 1 set setstr action:permit'
            ]
            list(map(lambda x: self.spsessions[0].execute(x, timeout=60), sub_cmd))
        else:
            self.spsessions[0].execute('subnet %s advertize enable' % self.new_static_route)
            self.spsessions[0].execute('subnet %s advertize-bgp enable' % self.new_static_route)
            self.spsessions[0].execute('subnet %s advertize-ospf enable' % self.new_static_route)
        time.sleep(15)

    def additionalTestingAndValidation(self):
        self.step.genStep("Verify SP1 advertises this route to other SP peers with its local ASN")
        exp_asn = self.bgp_on_sp['0']['config'][1]
        ret11 = self.BGPCli.verifyIncludeBGPLocalASN(self.spsessions[1], self.new_static_route, exp_asn, True)
        assert_true(ret11)

        self.step.genStep("Now disable 'Include BGP local ASN to routes sent to SD-WAN fabric'")
        self.spsessions[0].execute('no system auto-subnet add-local-asn')
        self.spsessions[0].execute('wr m')
        time.sleep(15)

        self.step.genStep("Verify SP1 removes its ASN# from advertising to remote peers")
        exp_asn = self.bgp_on_sp['0']['config'][1]
        ret22 = self.BGPCli.verifyIncludeBGPLocalASN(self.spsessions[1], self.new_static_route, exp_asn, False)
        assert_true(ret22)

    def after(self):
        self.step.genStep("Remove the static route [%s] from appliance %s" % (self.new_static_route, self.sp_names[0]))
        self.spsessions[0].execute('no subnet %s' % self.new_static_route)
        if self.is_821x:
            self.spsessions[0].execute('no rtmap custom_rtmap_to_subsh 1', timeout=60)
        self.spsessions[0].execute('wr m')
        time.sleep(5)

    def test_BGP_Local_ASN_TC_08(self):
        self.systemVxoaBGPLocalASNTemp()
