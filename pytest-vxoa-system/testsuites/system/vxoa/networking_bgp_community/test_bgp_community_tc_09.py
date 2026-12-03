import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_community,
    pytest.mark.Test_BGP_Community_TC_09
]
class Test_BGP_Community_TC_09(SystemVxoaBGPCommunityTemp, TestCase):
    """
    VXOA-50083: BGP Communities - TC9: SP1 configure bgp peer that advertises community string;
                enable tag bgp community and verify appliance subnet share these BGP routes with learned community
                as well as community configured in SP1 to remote SP peers.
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

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def additionalTestingAndValidation(self):
        self.vr2_comm = '1:11 2:22 3:33'
        self.step.genStep("In SP1 configure bgp peer that advertises community string: %s;" % self.vr2_comm)
        self.step.genStep("Config BGP on %s to send-community: %s" % (self.vr_names[1], self.vr2_comm))
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute("conf t")
        self.vrs[1]['vr_sess'].execute("route-map HJR permit 10")
        self.vrs[1]['vr_sess'].execute("set community %s additive" % self.vr2_comm)
        self.vrs[1]['vr_sess'].execute("exit")
        self.vrs[1]['vr_sess'].execute("router bgp %s" % self.bgp_on_vr['1']['asn'])
        self.vrs[1]['vr_sess'].execute("neighbor %s remote-as %s" % (self.ecva_wan1, self.bgp_on_sp['0']['config'][1]))
        self.vrs[1]['vr_sess'].execute("neighbor %s send-community" % self.ecva_wan1)
        self.vrs[1]['vr_sess'].execute("neighbor %s route-map HJR out" % self.ecva_wan1)
        self.vrs[1]['vr_sess'].execute("end")
        time.sleep(15)
        ret = self.vrs[1]['vr_sess'].execute("sh run | sec route-map HJR permit 10")
        self.step.genInfo(ret)

        self.exchangeWaitTime(60)

        self.step.genStep("verify appliance subnet share these BGP routes with learned community")
        self.step.genStep("as well as community configured in SP1 to remote SP peers")
        # Community
        bgp_route = self.bgp_on_vr['1']['subnet']
        exp_comm = "%s,%s" % (self.vr2_comm.replace(' ', ','), self.subnet_shared_matrix['0']['adv_bgp_community'][1])
        self.step.genStep("BGP route: %s, exp_comm: %s" % (bgp_route, exp_comm))
        ret = self.BGPCli.verifyTagBGPCommunities(self.spsessions[1], bgp_route, exp_comm, True)
        assert_true(ret)

    def test_BGP_Community_TC_09(self):
        self.systemVxoaBGPCommunityTemp()
