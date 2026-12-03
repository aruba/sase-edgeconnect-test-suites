import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_ike_publicip_natted_ip
]
class Test3rdPartyIpsecZscalerIkePublicipNattedIP(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-45447: Set IKE Identifier=IP ADDRESS and put natted public IP (<redacted-ip>) of WAN0; verify tunnel comes up and browsing works fine.

    author: yizhang
    """
    def init(self):
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0]
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def test_3rdpartyipsec_zscaler_ike_publicip_natted_ip(self):
        self.systemVxoa3rdPartyIpsecTemp()
