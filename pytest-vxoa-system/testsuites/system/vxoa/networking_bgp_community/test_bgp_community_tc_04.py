import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_community,
    pytest.mark.Test_BGP_Community_TC_04
]
class Test_BGP_Community_TC_04(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50066: BGP Communities - TC4: enable both tag bgp community and include bgp local asn
                and verify routes redistribution;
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

    def modifySubnetSharedSettings(self):
        self.step.genStep("Enable 'Tag BGP communities to routes sent to SD-WAN Fabric'")
        adv_comm_y = 'add-lcl-communities'
        self.spsessions[0].execute('system auto-subnet %s' % adv_comm_y)
        self.step.genStep("Configure three (Max is three) communities using format XX:XX;")
        three_bgp_communities = self.subnet_shared_matrix['0']['adv_bgp_community'][1]
        self.spsessions[0].execute('system auto-subnet local-communities %s' % three_bgp_communities)
        self.step.genStep("Enable 'Include BGP local ASN to routes sent to SD-WAN fabric'")
        self.spsessions[0].execute('system auto-subnet add-local-asn')
        self.spsessions[0].execute('wr m')
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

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
        self.step.genStep("Verify appliance subnet share all routes with ASN to remote peers.")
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

    def test_BGP_Community_TC_04(self):
        self.systemVxoaBGPCommunityTemp()
