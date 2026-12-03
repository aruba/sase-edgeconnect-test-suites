import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_paloalto_ike_auth_def_encry_def_ipsec_auth_def_encry_def,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoIkeAuthDefEncryDefIpsecAuthDefEncryDef(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46373: Set IKE auth:default, cryto: default; IPSec auth:default, encryption:default; verify tunnel comes up & end to end traffic inside the tuennl.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.ike_preshared_key = self.preshared_key #<redacted>
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = "default"
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = ""
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1] #60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1] #50

        self.remote_ip = self.drive_data['paloalto_remote_ip']
        self.palo_mgmt = self.drive_data['paloalto_mgmt']
        self.palo_auth = self.drive_data['paloalto_auth']
        self.palo_encry = self.drive_data['paloalto_encry']

    def before(self):
        self.paloalto = paloAltoTools({'mgmt_addr': self.palo_mgmt[0],
                                       'login': self.palo_mgmt[1],
                                       'password': self.palo_mgmt[2]})
        self.paloAltoUpdate(self.paloalto, self.palo_auth[0], self.palo_auth[0], random.choice(self.palo_encry), random.choice(self.palo_encry))

    def restore(self):
        self.paloAltoUpdate(self.paloalto)
        self.paloalto.close()

    def test_3rdpartyipsec_paloalto_ike_auth_def_encry_def_ipsec_auth_def_encry_def(self):
        self.systemVxoa3rdPartyIpsecTemp()
