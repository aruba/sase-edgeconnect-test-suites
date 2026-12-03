import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_interface_dhcp
]
class Test3rdPartyIpsecZscalerInterfaceDhcp(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42499: Test IPSec using DHCP enabled interface.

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

    def test_3rdpartyipsec_zscaler_interface_dhcp(self):
        self.systemVxoa3rdPartyIpsecTemp()

    def changeDeployment(self):
        self.step.genStep("Enable DHCP on interface wan0.")
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("system router rtr2 create interface wan0 wan")
        self.spsessions[0].execute("system router rtr2 dhcp vlan 0 outbound-max-bw 100000")
        self.spsessions[0].execute("system router rtr2 dhcp vlan 0 inbound-max-bw 100000")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)
        self.step.genInfo("Verify DHCP is enabled on interface wan0.")
        response = self.spsessions[0].execute("show system")
        assert_true(re.findall(r'wan0.*dhcp', response))

    def restore(self):
        self.step.genStep("Restore deployment mode.")
        self.spsessions[0].execute("no system router rtr2")
        cmds = [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))
