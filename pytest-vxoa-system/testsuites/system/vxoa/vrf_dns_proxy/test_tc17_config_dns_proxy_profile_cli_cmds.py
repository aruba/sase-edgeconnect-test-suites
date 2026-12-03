import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc17_config_dns_proxy_profile_cli_cmds
]
class TestVrfConfigDnsProxyProfileCliCmds(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-62242: Testcase for config dns proxy profile using cli cmds
    Author: mchavda
    Testplan/Testcase numbers: Code_Coverage.xlsx/Word testplan/29
    Test steps:
    1. Configure dns-proxy profile profile_C
    2. Verify dns-proxy profile profile_C
    """
    def test_tc17_config_dns_proxy_profile_cli_cmds(self):
        self.step.genStep("Configure DNS proxy profile")
        self.allspsessions[0].execute("show dns-proxy profile")
        self.allspsessions[0].execute(("dns-proxy profile profile_C server-ip " + lab_credentials.get('ip_0120') + " caching on"))
        out1 = self.allspsessions[0].execute("show dns-proxy profile")
        assert_true("profile_C" in out1)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.allspsessions[0].execute("no dns-proxy profile profile_C")
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
