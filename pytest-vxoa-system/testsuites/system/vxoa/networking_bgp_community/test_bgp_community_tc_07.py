import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_community,
    pytest.mark.Test_BGP_Community_TC_07
]
class Test_BGP_Community_TC_07(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50069: BGP Communities - TC7: verify above testcase (TC#6) works for all routes (remote local, static, BGP & OSPF).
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
        self.step.genStep("Now, in remote SP enable 'AS Path Propagate' feature")
        self.spsessions[1].execute('bgp as-path-advertise enable')
        self.spsessions[1].execute('wr m')
        time.sleep(15)

        self.step.genStep("Verify remote appliance forwards community & AS path to its local bgp peers")
        self.step.genStep("should work for all routes (remote local, static, BGP & OSPF).")
        # Community
        bgp_comm_remote = self.subnet_shared_matrix['1']['adv_bgp_community'][1]
        bgp_comm_local = self.subnet_shared_matrix['0']['adv_bgp_community'][1]
        exp_comm = '%s,%s' % (bgp_comm_local, bgp_comm_remote)
        # ASN
        bgp_asn_local = self.bgp_on_sp['1']['config'][1]
        bgp_asn_remote = self.bgp_on_sp['0']['config'][1]
        exp_asn = '%s %s' % (bgp_asn_local, bgp_asn_remote)
        # verify remote local
        remote_local = (lab_credentials.get('ip_1239') + '/24')
        self.step.genStep('Verify remote local: %s' % remote_local)
        ret_1 = getVRSpecifyRoute(self.vrs[4]['vr_sess'], remote_local, 1)
        self.verifyAdvertisedRouteCommunityAndASN(ret_1, exp_comm, exp_asn)
        # verify remote static
        remote_static = self.bgp_on_sp['0']['subnet'][0]
        self.step.genStep('Verify remote static: %s' % remote_static)
        ret_2 = getVRSpecifyRoute(self.vrs[4]['vr_sess'], remote_static, 1)
        self.verifyAdvertisedRouteCommunityAndASN(ret_2, exp_comm, exp_asn)
        # verify remote bgp
        remote_bgp = self.bgp_on_vr['1']['subnet']
        self.step.genStep('Verify remote bgp: %s' % remote_bgp)
        ret_3 = getVRSpecifyRoute(self.vrs[4]['vr_sess'], remote_bgp, 1)
        bgp_asn_vr2 = self.bgp_on_vr['1']['asn']
        exp_asnn = '%s %s %s' % (bgp_asn_local, bgp_asn_vr2, bgp_asn_remote)
        self.verifyAdvertisedRouteCommunityAndASN(ret_3, exp_comm, exp_asnn)
        # verify remote ospf
        remote_ospf = self.ospf_on_vr['3']['subnet']
        self.step.genStep('Verify remote ospf: %s' % remote_ospf)
        ret_4 = getVRSpecifyRoute(self.vrs[4]['vr_sess'], remote_ospf, 1)
        self.verifyAdvertisedRouteCommunityAndASN(ret_4, exp_comm, exp_asn)

    def test_BGP_Community_TC_07(self):
        self.systemVxoaBGPCommunityTemp()
