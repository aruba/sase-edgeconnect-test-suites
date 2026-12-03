import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_ipsec_mbb_temp import SystemVxoaVrfIpsecMbbTemp

pytestmark = [
    pytest.mark.test_vrf_ipsec_make_before_break_3rd_party,
    pytest.mark.test_zz_vrf_3rd_party_ipsec_mbb_teardown
]
class TestVrf3rdPartyIpsecMbbTeardown(SystemVxoaVrfIpsecMbbTemp, TestCase):
    """
    VXOA-60271: Teardown for vrf 3rd party IPsec Make Before Break test cases.
    Features: IPsec, IKEv1, IKEv2, Keyrotation, 3rd_party, Cisco_ipsec, VTI, crypto, Static_Routing, VRF
    author: Anil Rao
    """

    def test_zz_vrf_3rd_party_ipsec_mbb_teardown(self):
        self.removeBIO()
        self.delete_segments()

        self.step.genStep("############ Delete IPsec tunnel {} on VR1 ############".format(self.tunnel_name1_ikev1))
        self.delete_ipsec_tunnel_VR(self.vrs[0]['vr_sess'], self.tunnel_name1_ikev1)
#        self.delete_ipsec_tunnel_VR(self.vrs[0]['vr_sess'], 'Tunnel1')
        self.delete_crypto_VR(self.vrs[0]['vr_sess'], self.ecva_lan2_ip, self.ipsec_password, isakmp_profile=self.appliances[0])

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

        self.step.genStep("############ Delete IPsec tunnel {} on VR2 ############".format(self.tunnel_name2_ikev1))
        self.delete_ipsec_tunnel_VR(self.vrs[1]['vr_sess'], self.tunnel_name2_ikev1)
#        self.delete_ipsec_tunnel_VR(self.vrs[1]['vr_sess'], 'Tunnel1')
        self.delete_crypto_VR(self.vrs[1]['vr_sess'], self.ecvb_lan2_ip, self.ipsec_password, isakmp_profile=self.appliances[1])

        self.step.genStep("############ Get ECVB tunnel id ############")
        ecvb_tunnel_id = self.get_tunnel_id_using_alias(sp=self.sp2, tunnel_name=self.ipsec_ecvb)
#        ecvb_tunnel_id = self.get_tunnel_id_using_alias(sp=self.sp2, tunnel_name='IPSEC_VR2')
        self.step.genStep("############ Delete tunnel {} on ECVB ############".format(ecvb_tunnel_id))
        self.delete_3rd_party_tunnel(sp=self.sp2, tunnel_id=ecvb_tunnel_id)
        self.step.genStep("########## Delete static route to tgb3 eth1 in Default VRF via VR2-G1 on ECVB #############")
        self.delete_static_routes(self.sp2, vrf="Default")
