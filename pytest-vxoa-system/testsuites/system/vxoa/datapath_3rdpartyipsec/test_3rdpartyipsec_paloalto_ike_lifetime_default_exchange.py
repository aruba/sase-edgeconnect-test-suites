import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_paloalto,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_paloalto_ike_lifetime_default_exchange,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoIkeLifetimeDefaultExchange(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42382: Set IKE lifetime to default; verify IKE exchange reoccures after default interval.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.ike_lifetime = random.randint(1,1440)
        self.ike_preshared_key = self.preshared_key  # <redacted>
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_dh = self.ike_dh_data[1]  # 14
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

    def verifyIKELifetime(self):
        self.step.genStep("Verify actual IKE lifetime matches the value that set.")
        applianceCliToShell(self.spsessions[0])
        response = self.spsessions[0].execute("swanctl --list-sas")
        applianceShellToCli(self.spsessions[0])
        lifetime_matched = re.findall(r'established.*?(\d+).*?(\d+)', response)[0]
        lifetime = int(lifetime_matched[0]) + int(lifetime_matched[1])/60.0
        self.step.genInfo("Act IKE lifetime: %s, exp IKE lifetime: %s." % (lifetime, self.ike_lifetime))
        assert_true(abs(lifetime - self.ike_lifetime) <= self.ike_lifetime * 0.1)

    def test_3rdpartyipsec_paloalto_ike_lifetime_default_exchange(self):
        if self.beyond820:
            self.pt_tunnel = self.drive_data['pt_tunnel'][:1]

            self.createPtTunnel()
            self.verifyTunnelUp()

            self.verifyIKELifetime()
        else:
            self.step.genStep("This test case could only be executed on vxoa 8.2+.")
