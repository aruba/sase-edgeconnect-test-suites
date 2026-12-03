import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_reclassify_udp
]
class Test3rdPartyIpsecZscalerReclassifyUdp(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42514: Set udp traffic to match IPSec tunnel; add a route policy and set traffic (same traffic) to take other tunnels.  Select the flow under flows page and reclassify flow manually. Verify flow shows configured tunnel.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_identifier_type = self.ike_identifier_type_data[0]  # ufqdn
        self.ike_identifier = [self.fqdn[0], self.fqdn[0]]  # <redacted-email>
        self.ike_mode = self.ike_mode_data[0]  # aggressive
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0] #null
        self.reclassify = True

    def sendFlows(self):
        self.step.genStep("Send UDP traffic.")
        self.tg['tgsess'].execute(("nohup iperf -c " + lab_credentials.get('ip_0013') + " -u -b 1000M -t 1200 -p %s &") % self.port)
        time.sleep(3)

    def test_3rdpartyipsec_zscaler_reclassify_udp(self):
        if self.ike_version == '2':
            self.ike_identifier_remote = self.remote_ip
        else:
            self.ike_identifier_remote = ["", ""]
        self.systemVxoa3rdPartyIpsecResetReclassifyTemp()

    def restore(self):
        deleteRoutePolicies(self.spsessions[0])
