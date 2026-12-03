import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_ipsec_mbb_temp import SystemVxoaVrfIpsecMbbTemp

pytestmark = [
    pytest.mark.test_vrf_ipsec_make_before_break,
    pytest.mark.test_zz_vrf_ipsec_mbb_teardown
]
class TestVrfIpsecMbbTeardown(SystemVxoaVrfIpsecMbbTemp, TestCase):
    """
    VXOA-60262: Teardown section for vrf IPsec Make Before Break test cases.
    Features: IPsec, IKEv1, IKEv2, Keyrotation, SP-SP, VRF
    author: Anil Rao
    """

    def test_zz_vrf_ipsec_mbb_teardown(self):
        self.step.genStep("Get tunnel alias on which IPSec needs to be removed")
        self.hostname_spa = applianceGetBySp(RestURL.HOSTNAME, self.sp1)
        self.hostname_spb = applianceGetBySp(RestURL.HOSTNAME, self.sp2)
        self.label_MPLS1 = self.drive_data["all_wan_labels"][0]
        self.tunnel_alias_spa = "to_" + self.hostname_spb['hostname'] + "_" + self.label_MPLS1 + "-" + self.label_MPLS1
        self.tunnel_alias_spb = "to_" + self.hostname_spa['hostname'] + "_" + self.label_MPLS1 + "-" + self.label_MPLS1
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])
        self.ipsec_udp_mode = self.drive_data["encryption"][1]
        self.tunnel_down(sp=self.sp1, tunnel_name=self.tunnel_alias_spa)
        self.edit_tunnel_settings(wan_labelid=self.MPLS1[0], mode=self.ipsec_udp_mode, ike_rekey_timer=360,
                                  ipsec_rekey_timer=360, pfs_enable=False, exchangeMode=self.exchangeMode[0])
        self.tunnel_up(sp=self.sp1, tunnel_name=self.tunnel_alias_spa, ike_rekey_timer=360, ipsec_rekey_timer=360)
        self.removeBIO()
        self.delete_segments()
