import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_local_asn,
    pytest.mark.Test_BGP_Local_ASN_TC_02
]
class Test_BGP_Local_ASN_TC_02(SystemVxoaBGPLocalASNTemp, TestCase):
    """
    VXOA-50322: BGP Local ASN - TC2: From route page;
                disable "Include BGP local ASN to routes sent to SD-WAN fabric";
                verify appliance removes its local ASN# to all routes sent to remote SP peers;
    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 0
        self.vr_and_sp_reset = 0
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'disable',
                'adv_bgp_community': ['enable', '5:55,6:666,7:7777']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'disable',
                'adv_bgp_community': ['enable', '890:12345']
            }
        }

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def verifyIncludeBGPLocalASN(self):
        self.step.genStep("Verify appliance subnet share all routes without ASN to remote peers.")
        exp_sess = self.spsessions[1]
        exp_asn = self.bgp_on_sp['0']['config'][1]
        exp_include = False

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

    def test_BGP_Local_ASN_TC_02(self):
        self.systemVxoaBGPLocalASNTemp()
