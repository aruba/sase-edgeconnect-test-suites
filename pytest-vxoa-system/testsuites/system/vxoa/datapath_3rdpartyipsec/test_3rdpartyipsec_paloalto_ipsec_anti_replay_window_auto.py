import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_paloalto,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_paloalto_ipsec_anti_replay_window_auto,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoIpsecAntiReplayWindowAuto(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46579: Set "IPSec anti-replay window" to Auto; ensure tunnel is up & traffic inside the tunnel.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.ike_preshared_key = self.preshared_key #<redacted>
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1] #60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1] #50
        self.ipsec_replay = self.ipsec_replay_data[3]  #auto

        self.remote_ip = self.drive_data['paloalto_remote_ip']

    def test_3rdpartyipsec_paloalto_ipsec_anti_replay_window_auto(self):
        if self.beyond831:
            self.step.genStep("IPSec anti-replay windows AUTO is not supported from VXOA 8.3.1.")
        else:
            self.systemVxoa3rdPartyIpsecTemp()
