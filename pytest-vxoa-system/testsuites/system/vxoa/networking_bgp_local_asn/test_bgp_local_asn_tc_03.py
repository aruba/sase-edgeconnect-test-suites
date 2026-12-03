import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_local_asn,
    pytest.mark.Test_BGP_Local_ASN_TC_03
]
class Test_BGP_Local_ASN_TC_03(SystemVxoaBGPLocalASNTemp, TestCase):
    """
    VXOA-50327: BGP Local ASN - TC3: Enable Include BGP local ASN
                and add a new static route
                and verify appliance included its local ASN to all routes sent to remote SP peers.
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
        self.new_static_route = (lab_credentials.get('ip_0268') + '/32')

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def verifyIncludeBGPLocalASN(self):
        self.step.genStep("Verify appliance subnet share all routes with ASN to remote peers.")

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

    def additionalTestingAndValidation(self):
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

        self.step.genStep("Verify appliance advertises the new static route to remote peers with its own ASN.")
        # ASN
        exp_asn = self.bgp_on_sp['0']['config'][1]
        ret66 = self.BGPCli.verifyIncludeBGPLocalASN(self.spsessions[1], self.new_static_route, exp_asn, True)
        assert_true(ret66)

    def after(self):
        self.step.genStep("Remove the static route [%s] from appliance %s" % (self.new_static_route, self.sp_names[0]))
        self.spsessions[0].execute('no subnet %s' % self.new_static_route)
        if self.is_821x:
            self.spsessions[0].execute('no rtmap custom_rtmap_to_subsh 1', timeout=60)
        self.spsessions[0].execute('wr m')
        time.sleep(5)

    def test_BGP_Local_ASN_TC_03(self):
        self.systemVxoaBGPLocalASNTemp()
