import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_Route_Advertisement_TC3
]
class Test_BGP3_Route_Advertisement_TC3(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47652: BGP3 Route Advertisement Test Case 3 -
                Enable BGP & OSPF advertisement and disable SP peer advertisement and
                Verify particular route is only advertise to BGP & OSPF peers not to remote SP peers.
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
                'adv_bgp_to_ospf': ['enable', 1, 33, 8840],
                'adv_sp_to_ospf': ['enable', 2, 44, 8841],
                'adv_local_to_ospf': ['enable', 1, 55, 8842],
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
                    ['static', 66, 666]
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

        self.sp_sn_adv = [(lab_credentials.get('ip_0169') + '/32'), self.vr2_g2, 50, 'disable', 'enable', 'enable']

    def modifyBGPConfig(self):
        self.step.genStep("Enable BGP & OSPF advertisement and disable SP peer advertisement")

        self.step.genStep("DC-ECV config a route: %s" % self.sp_sn_adv)
        sn_cmd = "subnet %s nexthop %s" % (self.sp_sn_adv[0], self.sp_sn_adv[1])
        self.spsessions[0].execute('no %s' % sn_cmd)
        time.sleep(5)
        self.spsessions[0].execute(sn_cmd)
        self.spsessions[0].execute('%s metric %s' % (sn_cmd, self.sp_sn_adv[2]))
        if self.is_821x:
            # Subnet Shared
            ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
            self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
            ret_ss_out['custom_rtmap_to_subsh']['prio']['1'] = {
                "match": {
                    "prefix": self.sp_sn_adv[0],
                    "src_proto": "local"
                },
                "self": 1,
                "comment": "",
                "enabled": True,
                "gms_marked": False,
                "set": {
                    "action": "deny"
                }
            }
            res_ss = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
            self.step.genInfo("res_ss: %s" % res_ss)
            # BGP outbound
            ret_bgp_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
            self.step.genInfo("ret_bgp_out: %s" % ret_bgp_out)
            for key in ret_bgp_out:
                if str(key).startswith('bgp_'):
                    ret_bgp_out[str(key)]['prio']['1'] = {
                        "match": {
                            "prefix": (lab_credentials.get('ip_2963') + "/16"),
                            "src_proto": "local"
                        },
                        "self": 1,
                        "comment": "",
                        "enabled": True,
                        "gms_marked": False,
                        "set": {
                            "action": "permit"
                        }
                    }
            res_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, ret_bgp_out, self.sps[0])
            self.step.genInfo("res_bgp: %s" % res_bgp)
            # OSPF outbound
            ret_ospf_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sps[0])
            self.step.genInfo("ret_ospf_out: %s" % ret_ospf_out)
            ret_ospf_out['custom_rtmap_to_ospf']['prio']['1'] = {
                "match": {
                    "prefix": self.sp_sn_adv[0],
                    "src_proto": "local"
                },
                "self": 1,
                "comment": "",
                "enabled": True,
                "gms_marked": False,
                "set": {
                    "action": "permit"
                }
            }
            res_ospf = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, ret_ospf_out, self.sps[0])
            self.step.genInfo("res_ospf: %s" % res_ospf)
        else:
            self.spsessions[0].execute('%s advertize %s' % (sn_cmd, self.sp_sn_adv[3]))
            if not self.beyond_8173:
                self.spsessions[0].execute('%s advertize-routing %s' % (sn_cmd, self.sp_sn_adv[4]))
            else:
                self.spsessions[0].execute('%s advertize-bgp %s' % (sn_cmd, self.sp_sn_adv[4]))
            self.spsessions[0].execute('%s advertize-ospf %s' % (sn_cmd, self.sp_sn_adv[5]))

        self.spsessions[0].execute('wr m')
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def verifyBGPBehavior(self):
        self.step.genStep("Verify particular route is only advertise to BGP & OSPF peers not to remote SP peers")

        subnet_learned = self.BGPCli.getSubnet(self.spsessions[1], 'learned', 3)
        self.step.genStep("Subnet Learned on Site2-ECV: %s" % subnet_learned)
        assert_true(self.sp_sn_adv[0] not in subnet_learned)

        vr3_subnet = getVRRoutes(self.vrs[0]['vr_sess'])
        ret3 = self.BGPCli.verifySubnetExported([self.sp_sn_adv[0]], vr3_subnet)
        assert_true(ret3)

        vr4_subnet = getVRRoutes(self.vrs[1]['vr_sess'])
        ret4 = self.BGPCli.verifySubnetExported([self.sp_sn_adv[0]], vr4_subnet)
        assert_true(ret4)

    def after(self):
        self.step.genStep("DC-ECV remove route: %s" % self.sp_sn_adv)
        sn_cmd = "subnet %s nexthop %s" % (self.sp_sn_adv[0], self.sp_sn_adv[1])
        self.spsessions[0].execute('no %s' % sn_cmd)
        time.sleep(5)
        if self.is_821x:
            ret_ss_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, self.sps[0])
            self.step.genInfo("ret_ss_out: %s" % ret_ss_out)
            ret_ss_out['custom_rtmap_to_subsh']['prio'].pop('1')
            res_ss = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, ret_ss_out, self.sps[0])
            self.step.genInfo("res_ss: %s" % res_ss)

            ret_bgp_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sps[0])
            self.step.genInfo("ret_bgp_out: %s" % ret_bgp_out)
            for key in ret_bgp_out:
                if str(key).startswith('bgp_'):
                    ret_bgp_out[str(key)]['prio'].pop('1')
            res_bgp = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, ret_bgp_out, self.sps[0])
            self.step.genInfo("res_bgp: %s" % res_bgp)

            ret_ospf_out = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, self.sps[0])
            self.step.genInfo("ret_ospf_out: %s" % ret_ospf_out)
            ret_ospf_out['custom_rtmap_to_ospf']['prio'].pop('1')
            res_ospf = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_OSPF_OUT, ret_ospf_out, self.sps[0])
            self.step.genInfo("res_ospf: %s" % res_ospf)

    def test_BGP3_Route_Advertisement_TC3(self):
        self.systemVxoaBGPPhaseThreeTemp()