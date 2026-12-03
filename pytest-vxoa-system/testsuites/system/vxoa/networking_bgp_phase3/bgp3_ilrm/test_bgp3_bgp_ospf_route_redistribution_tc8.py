import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_BGP_OSPF_Route_Redistribute_TC8
]
class Test_BGP3_BGP_OSPF_Route_Redistribute_TC8(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47546: BGP3 BGP OSPF Route Redistribution Test Case 8 - Disable redistribution for all three
                BGP, Subnet share & Local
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
        self.step.genStep("Disable redistribution for all three BGP, Subnet share & Local")
        if self.is_821x:
            # Redistribute routes to OSPF
            ret_ospf_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sps[0])
            logging.info("ret_ospf_out: %s" % ret_ospf_out)
            for key in ret_ospf_out['custom_rtmap_to_ospf']['prio']:
                ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['action'] = 'deny'
            res_ospf_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, ret_ospf_out, self.sps[0])
            logging.info("res_ospf_out: %s" % res_ospf_out)
            self.spsessions[0].execute("ospf redistribute route-map custom_rtmap_to_ospf outbound")
        else:
            self.spsessions[0].execute('no ospf redistribute bgp')
            self.spsessions[0].execute('no ospf redistribute subnet-shared')
            self.spsessions[0].execute('no ospf redistribute local')
        self.spsessions[0].execute('wr m')

        self.step.genStep("Wait 60 seconds")
        time.sleep(60)

        self.step.genStep("Verify no route redistributed to OSPF")
        vr4_subnet = getVRRoutes(self.vrs[1]['vr_sess'], loops=3)
        assert_equal(len(vr4_subnet['ospf']), 0)

    def after(self):
        if self.is_821x:
            # Redistribute routes to OSPF
            ret_ospf_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sps[0])
            logging.info("ret_ospf_out: %s" % ret_ospf_out)
            for key in ret_ospf_out['custom_rtmap_to_ospf']['prio']:
                ret_ospf_out['custom_rtmap_to_ospf']['prio'][str(key)]['set']['action'] = 'permit'
            res_ospf_out = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, ret_ospf_out, self.sps[0])
            logging.info("res_ospf_out: %s" % res_ospf_out)
            self.spsessions[0].execute("ospf redistribute route-map custom_rtmap_to_ospf outbound")
            self.spsessions[0].execute("wr m")

    def test_BGP3_BGP_OSPF_Route_Redistribute_TC8(self):
        self.systemVxoaBGPPhaseThreeTemp()