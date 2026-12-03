import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_ike_publicip_local_ip
]
class Test3rdPartyIpsecZscalerIkePublicipLocalIP(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-45445: Set IKE Identifier=IP ADDRESS and put WAN0 IP (<redacted-ip>); verify tunnel comes up and browsing works fine.
    For IKEv2 tunnels, you must configure local and remote IKE IDs.
    For IKEv1 tunnels, remote IKE ID is optional. (we do not authenticate remote IKE ID)
    author: yizhang
    """
    def init(self):
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.local_ip[0]
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def test_3rdpartyipsec_zscaler_ike_publicip_local_ip(self):
        if self.ike_version == '2':
            self.step.genStep("For IKEv2 tunnels, this test is invalid. Local IKE ID should be set to local public IP.")
        else:
            self.systemVxoa3rdPartyIpsecTemp()
