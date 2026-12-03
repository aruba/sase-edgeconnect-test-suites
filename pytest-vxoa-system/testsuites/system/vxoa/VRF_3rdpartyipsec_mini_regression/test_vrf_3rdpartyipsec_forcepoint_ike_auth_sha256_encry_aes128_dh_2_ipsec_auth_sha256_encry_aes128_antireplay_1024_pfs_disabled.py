import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.test_vrf_3rdpartyipsec_forcepoint_ike_auth_sha256_encry_aes128_dh_2_ipsec_auth_sha256_encry_aes128_antireplay_1024_pfs_disabled
]

class TestVRF3rdPartyIpsecForcepointIkeAuthSha256EncryAes128Dh2IpsecAuthSha256EncryAes128Antireplay1024PfsDisabled(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-47339: Configure IKE Parameters: SHA2-256, AES-128, DH2, lifetime:1440, DPD:300 secs & 5 retry, USER_FQDN with device id, Main mode; IPSec parameters: SHA2-256, AES-128, Anti-replay 1024, lifetime 480, PFS disabled.  Ensure tunnel is up and able to browse over it.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[1] #sha256
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[0] #2
        self.ike_lifetime = self.ike_lifetime_data[0] #1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  #300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ike_identifier_type = self.ike_identifier_type_data[0] #ufqdn
        self.ike_identifier = self.drive_data['forcepoint_ufqdn_id'][0]
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[1] #sha256
        self.ipsec_encryption = self.ipsec_encryption_data[3]  # aes128
        self.ipsec_pfs_enable = False
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0] #480

        self.remote_ip = self.drive_data['forcepoint_remote_ip']

    def test_vrf_3rdpartyipsec_forcepoint_ike_auth_sha256_encry_aes128_dh_2_ipsec_auth_sha256_encry_aes128_antireplay_1024_pfs_disabled(self):
        self.systemVxoa3rdPartyIpsecTemp()
