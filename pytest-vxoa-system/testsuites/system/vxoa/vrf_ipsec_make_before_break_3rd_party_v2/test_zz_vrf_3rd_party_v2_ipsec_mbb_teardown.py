import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_ipsec_mbb_temp import SystemVxoaVrfIpsecMbbTemp

pytestmark = [
    pytest.mark.test_vrf_ipsec_make_before_break_3rd_party_v2,
    pytest.mark.test_zz_vrf_3rd_party_v2_ipsec_mbb_teardown
]
class TestVrf3rdPartyV2IpsecMbbTeardown(SystemVxoaVrfIpsecMbbTemp, TestCase):
    """
    VXOA-60279: Teardown for vrf 3rd party IKEv2/IPsec Make Before Break test cases.
    Features: IPsec, IKEv1, IKEv2, Keyrotation, 3rd_party, Cisco_ipsec, VTI, crypto, Static_Routing, VRF
    author: Anil Rao
    """

    def test_zz_vrf_3rd_party_v2_ipsec_mbb_teardown(self):
        self.removeBIO()
        self.delete_segments()

        self.step.genStep("############ Delete IPsec tunnel on VR1 ############")
        self.delete_ipsec_tunnel_VR(self.vrs[0]['vr_sess'], 'Tunnel1')
        self.delete_crypto_VR_v2(self.vrs[0]['vr_sess'], ipsec_profile=self.ipsec_profile)

        self.step.genStep("############ Get ECVA tunnel id ############")
        ecva_tunnel_id = self.get_tunnel_id_using_alias(sp=self.sp1, tunnel_name=self.ipsec_ecva)
        self.step.genStep("############ Delete tunnel {} on ECVA ############".format(ecva_tunnel_id))
        self.delete_3rd_party_tunnel(sp=self.sp1, tunnel_id=ecva_tunnel_id)
        self.step.genStep("########## Delete static route to tga3 eth1 in Default VRF via VR1-G1 on ECVA #############")
        self.delete_static_routes(self.sp1, vrf="Default")
        self.step.genStep("########## Delete vti tunnel vti1 on ECVA #############")
        self.deleteVTIInterfaceCLI(self.spsessions[0],"vti1")
        self.step.genStep("########## Delete static route to tgb3 eth1 via {} on VR1 #############".format(self.tunnel_name1_ikev1))
        cmd_list1 = ["conf t",
                     "no ip route "+self.tg_ip_nw[2]+" "+self.tg_ip_nw[3]+" "+self.tunnel_name1_ikev1,
                     "ip route "+self.tg_ip_nw[2]+" "+self.tg_ip_nw[3]+" "+self.ecva_lan2_ip,
                     "end",
                     "wr"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list1)
        time.sleep(25)
        self.step.genStep("########## Delete static route to tgb3 eth1 in Default VRF via VR2-G1 on ECVB #############")
        self.delete_static_routes(self.sp2, vrf="Default")
