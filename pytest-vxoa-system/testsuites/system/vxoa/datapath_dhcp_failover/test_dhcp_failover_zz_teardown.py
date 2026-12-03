import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_dhcp_failover,
    pytest.mark.datapath_dhcp_failover,
    pytest.mark.test_dhcp_failover_zz_teardown
]
class TestDhcpFailoverTeardown(SystemVxoaDhcpFailoverTemp, TestCase):
    """
    Teardown for DHCP Failover Test Cases.

    author: yizhang
    """
    def init(self):
        pass

    def test_dhcp_failover_zz_teardown(self):
        self.restoreDeployment()

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
