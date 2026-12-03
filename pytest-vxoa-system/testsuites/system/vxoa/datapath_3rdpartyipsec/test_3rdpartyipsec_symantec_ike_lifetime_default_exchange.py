import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_lifetime_default_exchange
]
class Test3rdPartyIpsecSymantecIkeLifetimeDefaultExchange(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42436: Set IKE lifetime to default; verify IKE exchange reoccures after default interval.

    author: yizhang
    """
    def init(self):
        self.ike_lifetime = random.randint(100,1440)
        self.ipsec_pfs_enable = True
        self.remote_ip = self.drive_data['symantec_remote_ip']

    def verifyIKELifetime(self):
        self.step.genStep("Verify actual IKE lifetime matches the value that set.")
        applianceCliToShell(self.spsessions[0])
        response = self.spsessions[0].execute("swanctl --list-sas")
        applianceShellToCli(self.spsessions[0])
        lifetime_matched = re.findall(r'established.*?(\d+).*?(\d+)', response)[0]
        lifetime = int(lifetime_matched[0]) + int(lifetime_matched[1])/60.0
        self.step.genInfo("Act IKE lifetime: %s, exp IKE lifetime: %s." % (lifetime, self.ike_lifetime))
        logging.info("Expectation: Difference b/w Actual & Expected IKE Lifetime to be within +/- 15% of Expected IKE Lifetime")
        assert_true(abs(lifetime - self.ike_lifetime) <= self.ike_lifetime * 0.15)

    def test_3rdpartyipsec_symantec_ike_lifetime_default_exchange(self):
        if self.beyond820:
            self.pt_tunnel = self.drive_data['pt_tunnel'][:1]
            self.createPtTunnel()
            self.verifyTunnelUp()
            self.verifyIKELifetime()
        else:
            self.step.genStep("This test case could only be executed on vxoa 8.2+.")
