import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_BGP_OSPF_Route_Redistribute_TC1
]
class Test_BGP3_BGP_OSPF_Route_Redistribute_TC1(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47539: BGP3 BGP OSPF Route Redistribution Test Case 1 - Redistribute BGP routes to OSPF with Metric Type E1
    author: jhuang
    """
    def init(self):
        self.sp_names = ['DC-ECV']
        self.vr_names = ['VR3-DC', 'VR4-DC']
        self.vr_x_route = (lab_credentials.get('ip_2963'))
        self.sp_x_route = '%s/16' % self.vr_x_route
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 100, self.dc_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr3_g1, 103, 'enable', 0, 'branch', 511, self.peer_pwd, 'enable', 100, 0, 30, 90, 20]
                ],
                'subnet': [(lab_credentials.get('ip_0047') + '/32')]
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
            }
        }
        self.ospf_on_sp = {
            '0': {
                'ospf': 'enable',
                'router_id': self.dc_lan1,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['enable', 1, 33, 8840],
                'adv_sp_to_ospf': ['disable', 2, 44, 8841],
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
        # do not need tunnels for this case
        self.tunnels = []
        self.vr_and_sp_setup = 1
        self.vr_and_sp_reset = 1

    def before(self):
        configVRRoutes(self.vrs[0]['vr_sess'], (lab_credentials.get('ip_2454')), (lab_credentials.get('ip_0895')))

    def verifyOSPFAdvertise(self):
        self.step.genStep("Verify Local BGP Learned routes")
        local_bgp_learned = self.BGPCli.getLearnedRoutes(self.spsessions[0], 'bgp', 'local_bgp')
        self.step.genInfo("Local BGP-Learned on DC-ECV: %s" % local_bgp_learned)
        assert_true((lab_credentials.get('ip_2454') + '/32') in local_bgp_learned)

        self.step.genStep("Verify Redistribute BGP routes to OSPF")
        vr4_subnet = getVRRoutes(self.vrs[1]['vr_sess'], loops=3)
        ret = self.BGPCli.verifySubnetExported(local_bgp_learned, vr4_subnet)
        assert_true(ret)

        self.step.genStep("Verify BGP routes were redistributed with type E1")
        ret1 = self.vrs[1]['vr_sess'].execute(("show ip route | include " + lab_credentials.get('ip_2454')))
        self.step.genInfo(ret1)
        assert_true('E1' in str(ret1) and '/34' in str(ret1))
        self.step.genStep("Verify BGP routes were redistributed with metric (33+1=34), and Tag 8840")
        ret2 = self.vrs[1]['vr_sess'].execute(("show ip route " + lab_credentials.get('ip_2454')))
        self.step.genInfo(ret2)
        assert_true('metric 34' in str(ret2))
        assert_true('Tag 8840' in str(ret2))

    def after(self):
        configVRRoutes(self.vrs[0]['vr_sess'], (lab_credentials.get('ip_2454')), (lab_credentials.get('ip_0895')), do_remove='remove')

    def test_BGP3_BGP_OSPF_Route_Redistribute_TC1(self):
        self.systemVxoaBGPPhaseThreeTemp()