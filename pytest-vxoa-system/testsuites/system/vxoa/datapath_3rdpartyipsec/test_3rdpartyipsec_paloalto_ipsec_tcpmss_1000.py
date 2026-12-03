import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_paloalto,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_paloalto_ipsec_tcpmss_1000,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoIpsecTcpmss1000(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46519: Set Max TCP MSS on system page to 1000; verify tunnel comes up and appliance limits TCP MSS to 1000.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.tcpmss = '1000'
        self.ike_preshared_key = self.preshared_key  # <redacted>
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_dh = self.ike_dh_data[1]  # 14
        self.ike_lifetime = self.ike_lifetime_data[1]  # 60
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3]  # aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0]  # 14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1]  # 60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1]  # 50
        self.remote_ip = self.drive_data['paloalto_remote_ip']

    def restore(self):
        self.configMaxTcpMss()

    def test_3rdpartyipsec_paloalto_ipsec_tcpmss_1000(self):
        self.systemVxoa3rdPartyTcpmssTemp()