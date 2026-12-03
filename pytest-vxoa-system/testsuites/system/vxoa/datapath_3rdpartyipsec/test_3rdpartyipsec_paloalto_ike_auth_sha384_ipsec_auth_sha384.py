import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_paloalto,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_paloalto_ike_auth_sha384_ipsec_auth_sha384,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoIkeAuthSha384IpsecAuthSha384(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46260: Set IKE & IPSec "auth-algorithm" to Sha384; verify tunnel comes up & end to end traffic works thru tunnel.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.ike_preshared_key = self.preshared_key #<redacted>
        self.ike_auth = self.ike_auth_data[2] #sha384test_UpgradeToLatestFrom6045_45885
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[2] #sha384
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1] #60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1] #50

        self.remote_ip = self.drive_data['paloalto_remote_ip']
        self.palo_mgmt = self.drive_data['paloalto_mgmt']
        self.palo_auth = self.drive_data['paloalto_auth']

    def before(self):
        self.paloalto = paloAltoTools({'mgmt_addr': self.palo_mgmt[0],
                                       'login': self.palo_mgmt[1],
                                       'password': self.palo_mgmt[2]})
        self.paloAltoUpdate(self.paloalto, self.palo_auth[2], self.palo_auth[2])

    def restore(self):
        self.paloAltoUpdate(self.paloalto)
        self.paloalto.close()

    def test_3rdpartyipsec_paloalto_ike_auth_sha384_ipsec_auth_sha384(self):
        self.systemVxoa3rdPartyIpsecTemp()
