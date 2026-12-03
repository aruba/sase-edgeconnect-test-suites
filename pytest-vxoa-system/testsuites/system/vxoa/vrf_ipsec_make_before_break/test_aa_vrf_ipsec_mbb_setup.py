import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_ipsec_mbb_temp import SystemVxoaVrfIpsecMbbTemp

pytestmark = [
    pytest.mark.test_vrf_ipsec_make_before_break,
    pytest.mark.test_aa_vrf_ipsec_mbb_setup
]
class TestVrfIpsecMbbSetup(SystemVxoaVrfIpsecMbbTemp, TestCase):
    """
    VXOA-60248: Setup for vrf IPsec Make Before Break test cases. Features IPsec, IKEv1, IKEv2, Keyrotation, SP-SP, VRF
    author: Anil Rao
    """

    def test_aa_vrf_ipsec_mbb_setup(self):
        self.add_segments()
        self.set_label()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.removeBIO()
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])
        self.ipsec_mode = self.drive_data["encryption"][1]
        self.edit_tunnel_settings(wan_labelid=self.MPLS1[0], mode=self.ipsec_mode, ike_rekey_timer=18,
                                  ipsec_rekey_timer=30, pfs_enable=False, exchangeMode=self.exchangeMode[0])
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": self.MPLS1, "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": [], "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])
