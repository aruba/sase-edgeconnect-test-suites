import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_paloalto,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_paloalto_ike_encry_aes256_ipsec_encry_aes128,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoIkeEncryAes256IpsecEncryAes128(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46515: Set IKE cryto: aes256; IPSec encryption: aes128; verify tunnel comes up & end to end traffic inside the tuennl.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.ike_preshared_key = self.preshared_key #<redacted>
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[2] #aes256
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[2] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1] #60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1] #50

        self.remote_ip = self.drive_data['paloalto_remote_ip']
        self.palo_mgmt = self.drive_data['paloalto_mgmt']
        self.palo_encry = self.drive_data['paloalto_encry']

    def before(self):
        self.paloalto = paloAltoTools({'mgmt_addr': self.palo_mgmt[0],
                                       'login': self.palo_mgmt[1],
                                       'password': self.palo_mgmt[2]})
        self.paloAltoUpdate(self.paloalto, ike_encry=self.palo_encry[1], ipsec_encry=self.palo_encry[0])

    def restore(self):
        self.paloAltoUpdate(self.paloalto)
        self.paloalto.close()

    def test_3rdpartyipsec_paloalto_ike_encry_aes256_ipsec_encry_aes128(self):
        self.systemVxoa3rdPartyIpsecTemp()
