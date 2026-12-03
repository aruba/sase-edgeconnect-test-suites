import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_paloalto,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_paloalto_ike_identifier_ufqdn_mode_aggressive,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoIkeIdentifierUfqdnModeAggressive(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46560: IKE Identifier using User_FDQN with Aggressive mode.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.ike_preshared_key = self.preshared_key #<redacted>
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_identifier_type = self.ike_identifier_type_data[0] #ufqdn
        self.ike_identifier = self.drive_data['fqdn'][0] #<redacted-email>
        self.ike_mode = self.ike_mode_data[0] #aggressive
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1] #60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1] #50

        self.remote_ip = self.drive_data['paloalto_remote_ip']
        self.palo_mgmt = self.drive_data['paloalto_mgmt']

    def before(self):
        self.paloalto = paloAltoTools({'mgmt_addr': self.palo_mgmt[0],
                                       'login': self.palo_mgmt[1],
                                       'password': self.palo_mgmt[2]})
        self.paloAltoUpdateIdentifier(self.paloalto, id_type=self.ike_identifier_type, id_match=self.ike_identifier, mode=self.ike_mode)

    def restore(self):
        self.paloAltoUpdateIdentifier(self.paloalto)
        self.paloalto.close()

    def test_3rdpartyipsec_paloalto_ike_identifier_ufqdn_mode_aggressive(self):
        self.systemVxoa3rdPartyIpsecTemp()
