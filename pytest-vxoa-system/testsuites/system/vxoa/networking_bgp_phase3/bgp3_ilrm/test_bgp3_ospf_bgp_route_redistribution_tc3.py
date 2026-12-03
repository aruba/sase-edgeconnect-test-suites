import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_OSPF_BGP_Route_Redistribute_TC3
]
class Test_BGP3_OSPF_BGP_Route_Redistribute_TC3(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47595: BGP3 OSPF BGP Route Redistribution Test Case 3 - Redistribute OSPF routes to BGP without Filter Tag,
                to Ecorg peers with Filter Tag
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
                'adv_bgp_to_ospf': ['disable', 1, 33, 8840],
                'adv_sp_to_ospf': ['disable', 2, 44, 8841],
                'adv_local_to_ospf': ['disable', 1, 55, 8842],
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
                    ['static', 66, 666],
                    ['connected', 77, 777]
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

    def before(self):
        configVRRoutes(self.vrs[1]['vr_sess'], (lab_credentials.get('ip_2484')), (lab_credentials.get('ip_0901')))

    def verifyOSPFAdvertise(self):
        self.step.genStep("Enable Redistribute OSPF routes to BGP with Filter Tag: 0")
        if self.is_821x:
            rtmap_bgp_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
            for key in rtmap_bgp_out:
                if str(key).startswith('bgp_'):
                    for pri in rtmap_bgp_out[str(key)]['prio']:
                        if rtmap_bgp_out[str(key)]['prio'][str(pri)]['match']['src_proto'] == 'ospf':
                            rtmap_bgp_out[str(key)]['prio'][str(pri)]['set']['action'] = 'permit'
            self.step.genInfo("rtmap_bgp_out: %s" % rtmap_bgp_out)
            ret_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, rtmap_bgp_out, self.sps[0])
            self.step.genInfo("ret_bgp: %s" % ret_bgp)
        else:
            self.spsessions[0].execute('bgp redistribute ospf')
            self.spsessions[0].execute('bgp redistribute ospf filter 0')
        self.spsessions[0].execute('wr m')
        time.sleep(15)

        self.step.genStep("Enable Redistribute OSPF routes to Ecorg peers with Filter Tag: 666")
        self.step.genStep("On VXOA 8.1.7.x and 8.1.9.x, set Filter Tag: 666 means filter out")
        self.step.genStep("Post upgrade to VXOA 8.2.1.x, it is a route-map rule to Deny OSPF routes with Tag: 666")
        if self.is_821x:
            rtmap_sps_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
            for key in rtmap_sps_out:
                if str(key).startswith('custom_'):
                    rtmap_sps_out[str(key)]['prio']['25'] = {
                        "match": {
                            "src_proto": "ospf",
                            "ospf_tag": "666"
                        },
                        "self": 25,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "set": {
                            "action": "deny"
                        }
                    }
                    rtmap_sps_out[str(key)]['prio']['30'] = {
                        "match": {
                            "src_proto": "ospf",
                        },
                        "self": 30,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "set": {
                            "action": "permit"
                        }
                    }
            self.step.genInfo("rtmap_sps_out: %s" % rtmap_sps_out)
            ret_sps = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, rtmap_sps_out, self.sps[0])
            self.step.genInfo("ret_sps: %s" % ret_sps)
        else:
            self.spsessions[0].execute('system auto-subnet ospf-redistribute enable')
            self.spsessions[0].execute('system auto-subnet ospf-redistribute filter 666')
        self.spsessions[0].execute('wr m')
        time.sleep(15)

        self.step.genStep("Verify OSPF learned routes with Tag 666(for VR static) and Tag 777(for VR connected)")
        ospf_learned_with_tag_666 = self.BGPCli.getOSPFLearnedRoutes(self.spsessions[0], 'both', 666)
        assert_true((lab_credentials.get('ip_2484') + '/32') in ospf_learned_with_tag_666)
        ospf_learned_with_tag_777 = self.BGPCli.getOSPFLearnedRoutes(self.spsessions[0], 'both', 777)
        assert_true(self.drive_data['ospf_learned_nw'][0] in ospf_learned_with_tag_777)

        self.step.genStep("Verify appliance filters TAG (666) routes from subnet sharing only;")
        subnet_learned = self.BGPCli.getSubnet(self.spsessions[1], 'learned')
        self.step.genInfo("Subnet Learned on Site2-ECV: %s" % subnet_learned)
        assert_true((lab_credentials.get('ip_2484') + '/32') not in subnet_learned)
        assert_true(self.drive_data['ospf_learned_nw'][0] in subnet_learned)

        self.step.genStep("TAG (666) routes should get redistributed to BGP peer(s).")
        vr3_subnet = getVRRoutes(self.vrs[0]['vr_sess'], loops=10)
        ret1 = self.BGPCli.verifySubnetExported(ospf_learned_with_tag_666, vr3_subnet)
        assert_true(ret1)
        ret2 = self.BGPCli.verifySubnetExported(ospf_learned_with_tag_777, vr3_subnet)
        assert_true(ret2)

    def after(self):
        configVRRoutes(self.vrs[1]['vr_sess'], (lab_credentials.get('ip_2484')), (lab_credentials.get('ip_0901')), do_remove='remove')
        if self.is_821x:
            self.spsessions[0].execute('no rtmap custom_rtmap_to_subsh 25')
            self.spsessions[0].execute('wr m')

    def test_BGP3_OSPF_BGP_Route_Redistribute_TC3(self):
        self.systemVxoaBGPPhaseThreeTemp()