import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_local_asn,
    pytest.mark.Test_BGP_Local_ASN_TC_10
]
class Test_BGP_Local_ASN_TC_10(SystemVxoaBGPLocalASNTemp, TestCase):
    """
    VXOA-50336: BGP Local ASN - TC10: SP2 configure ebgp peer and enable AS Path Propagate,
                Verify SP2 redistributes these ibgp routes to its ebgp peer with SP1's ASN, and SP2's ASN.
    author: jhuang
    """

    def init(self):
        self.vr_and_sp_setup = 0
        self.vr_and_sp_reset = 0
        # subnet shared matrix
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
        self.step.genStep("In SP2 configure ebgp peer & enable 'AS Path Propagate' feature on bgp page.")
        self.spsessions[1].execute("bgp as-path-advertise enable")
        self.spsessions[1].execute("wr m")
        time.sleep(15)

        self.step.genStep("Verify SP2 shows iBGP learned routes from SP1 via subnet share with SP1's ASN.")
        ibgp_route = self.bgp_on_vr['0']['subnet']
        exp_asn = self.bgp_on_sp['0']['config'][1]
        self.step.genStep("iBPG: %s" % ibgp_route)
        ret44 = self.BGPCli.verifyIncludeBGPLocalASN(self.spsessions[1], ibgp_route, exp_asn, True)
        assert_true(ret44)

        self.step.genStep("Verify SP2 redistributes these ibgp routes to its ebgp peer with SP1's ASN, and SP2's ASN.")
        # ASN
        bgp_asn_local = self.bgp_on_sp['1']['config'][1]
        bgp_asn_remote = self.bgp_on_sp['0']['config'][1]
        exp_asn = '%s %s' % (bgp_asn_local, bgp_asn_remote)
        ret_1 = getVRSpecifyRoute(self.vrs[4]['vr_sess'], ibgp_route, 1)
        self.verifyAdvertisedRouteCommunityAndASN(ret_1, '', exp_asn, 0, 1)

    def test_BGP_Local_ASN_TC_10(self):
        self.systemVxoaBGPLocalASNTemp()
