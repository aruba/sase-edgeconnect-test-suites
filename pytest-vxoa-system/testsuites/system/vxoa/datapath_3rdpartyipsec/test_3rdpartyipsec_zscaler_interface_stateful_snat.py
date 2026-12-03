import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_zscaler_interface_stateful_snat
]
class Test3rdPartyIpsecZscalerInterfaceStatefulSnat(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42504: Test IPSec with "Stateful + SNAT" and observe the behavior.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0] #null

    def test_3rdpartyipsec_zscaler_interface_stateful_snat(self):
        self.systemVxoa3rdPartyIpsecTemp()

    def changeDeployment(self):
        self.step.genStep("Set interface wan0 firewall mode to 'Stateful+SNAT'.")
        mode = '2'
        self.setFirewallMode('wan0', mode)
        assert_true(self.getFirewallMode('wan0') == mode)

    def restore(self):
        self.step.genStep("Restore deployment mode.")
        self.spsessions[0].execute("no system router rtr2")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
