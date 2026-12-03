import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_ssh,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmp,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.test_999_vrf_mgmt_svcs_teardown
]
class TestVrfMgmtSvcsTearDown(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-56510: Teardown for vrf management services all testcases
    features: management services
    author: rbaranwal
    """

    def test_999_vrf_mgmt_svcs_teardown(self):
        self.delete_segments()
        self.disable_vrf()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.wanemsession = createWanemCliSession()
        cmd = "route del default gw " + self.eth0_gateway
        self.wanemsession.execute(cmd)
        self.step.genInfo("Revert ntp alarm check interval to 15min")
        spsess = self.spsession[self.sp1['name']]
        self.configure_NTP_alarm_time(spsess, 15)




