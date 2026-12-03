import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_community,
    pytest.mark.Test_BGP_Community_TC_08
]
class Test_BGP_Community_TC_08(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50081: BGP Communities - TC8: based on TC#4, add a static route;
                verify appliance advertises community & ASN to remote peers via sub share.
    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 1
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

    def verifyTagBGPCommunities(self):
        self.step.genStep("Verify Tag BGP Communities on remote appliance: %s" % self.sp_names[1])
        exp_sess = self.spsessions[1]
        exp_comm = self.subnet_shared_matrix['0']['adv_bgp_community'][1]
        exp_tagged = True
        exp_com_str = "with three communities: %s" % exp_comm
        self.step.genStep("Verify appliance redistributes all routes to remote peers %s" % exp_com_str)

        local_route = (lab_credentials.get('ip_1251') + '/24')
        self.step.genStep("Local: %s" % local_route)
        ret1 = self.BGPCli.verifyTagBGPCommunities(exp_sess, local_route, exp_comm, exp_tagged)
        assert_true(ret1)

        static_route = self.bgp_on_sp['0']['subnet'][0]
        self.step.genStep("Static: %s" % static_route)
        ret2 = self.BGPCli.verifyTagBGPCommunities(exp_sess, static_route, exp_comm, exp_tagged)
        assert_true(ret2)

        bgp_route = self.bgp_on_vr['1']['subnet']
        self.step.genStep("BGP: %s" % bgp_route)
        ret3 = self.BGPCli.verifyTagBGPCommunities(exp_sess, bgp_route, exp_comm, exp_tagged)
        assert_true(ret3)

        ospf_route = self.ospf_on_vr['3']['subnet']
        self.step.genStep("OSPF: %s" % ospf_route)
        ret4 = self.BGPCli.verifyTagBGPCommunities(exp_sess, ospf_route, exp_comm, exp_tagged)
        assert_true(ret4)

    def verifyIncludeBGPLocalASN(self):
        self.step.genStep("Verify appliance subnet share all routes without ASN to remote peers.")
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
            self.spsessions[0].execute('subnet %s' % self.new_static_route)
        else:
            self.spsessions[0].execute('subnet %s advertize enable' % self.new_static_route)
            self.spsessions[0].execute('subnet %s advertize-bgp enable' % self.new_static_route)
            self.spsessions[0].execute('subnet %s advertize-ospf enable' % self.new_static_route)
        time.sleep(15)

        self.step.genStep("Verify appliance advertises community & ASN to remote peers via subnet shared.")
        # Community
        exp_comm = self.subnet_shared_matrix['0']['adv_bgp_community'][1]
        exp_com_str = "with three communities: %s" % exp_comm
        self.step.genStep("Verify appliance redistributes the new static route to remote peers %s" % exp_com_str)
        ret1 = self.BGPCli.verifyTagBGPCommunities(self.spsessions[1], self.new_static_route, exp_comm, True)
        assert_true(ret1)
        # ASN
        exp_asn = self.bgp_on_sp['0']['config'][1]
        ret22 = self.BGPCli.verifyIncludeBGPLocalASN(self.spsessions[1], self.new_static_route, exp_asn, True)
        assert_true(ret22)

    def after(self):
        self.step.genStep("Remove the static route [%s] from appliance %s" % (self.new_static_route, self.sp_names[0]))
        self.spsessions[0].execute('no subnet %s' % self.new_static_route)
        self.spsessions[0].execute('wr m')
        time.sleep(5)

    def test_BGP_Community_TC_08(self):
        self.systemVxoaBGPCommunityTemp()
