import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_forcepoint,
    pytest.mark.datapath_3rdpartyipsec_common
]
class Test3rdPartyIpsecForcepointIkeAuthSha1EncryAes128Dh2IpsecAuthSha1EncryAutoAntireplayAutoPfsDisabled(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-47256: Configure IKE Parameters: SHA1, AES-128, DH2, lifetime:1440, DPD:300 secs & 5 retry, USER_FQDN with device id, Main mode; IPSec parameters: SHA1, Auto, Anti-replay "auto", lifetime 480, PFS disabled.  Ensure tunnel is up and able to browse over it.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[0] #2
        self.ike_lifetime = self.ike_lifetime_data[0] #1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  #300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  #5
        self.ike_identifier_type = self.ike_identifier_type_data[0] #ufqdn
        self.ike_identifier = self.drive_data['forcepoint_ufqdn_id'][0]
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[2]  # auto
        self.ipsec_pfs_enable = False
        self.ipsec_replay = self.ipsec_replay_data[3] #auto
        self.ipsec_lifetime = self.ipsec_lifetime_data[0] #480

        self.remote_ip = self.drive_data['forcepoint_remote_ip']

    def test_3rdpartyipsec_forcepoint_ike_auth_sha1_encry_aes128_dh_2_ipsec_auth_sha1_encry_auto_antireplay_auto_pfs_disabled(self):
        if self.beyond831:
            self.step.genStep("IPSec anti-replay windows auto is not supported from VXOA 8.3.1.")
        else:
            self.systemVxoa3rdPartyIpsecTemp()
