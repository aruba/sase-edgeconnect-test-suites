import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_161_mgmt_svcs_snmptrap_other_services_neg
]
class TestMgmtSvcsSnmptrapOtherSvcsNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59787: Testcase to Verify SNMP Trap is not affected by changing the src interface of other management services.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_161_mgmt_svcs_snmptrap_other_services_neg(self):
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.source_ip = self.sp1['mgmt_addr']
        # Configure snmptrap receiver on tgb management ip
        snmptrap_hostsess = self.tg_server['tgsess']
        snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        # Configure snmptrap receiver via lan0 interface, configure tgb-eth1 as snmptrap receiver ip
        snmptrap_hostsess = self.tg_server['tgsess']
        snmptrap_ip = self.local_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        # Configure snmptrap receiver via wan0 interface, configure wanem-eth2 as snmptrap receiver ip
        snmptrap_hostsess = createWanemCliSession()
        snmptrap_ip = self.wanem_datapath_ip
        self.configureSnmpTrapReceiver(self.sp1, snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        self.updateMGMTServices(self.sp1['name'], sshd="any", node="any",
                                ntpd="lan2", netflowd="wan0", syslogd="any")

        # Configure snmptrap receiver on tgb management ip
        snmptrap_hostsess = self.tg_server['tgsess']
        snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        # Configure snmptrap receiver via lan0 interface, configure tgb-eth1 as snmptrap receiver ip
        snmptrap_hostsess = self.tg_server['tgsess']
        snmptrap_ip = self.local_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        # Configure snmptrap receiver via wan0 interface, configure wanem-eth2 as snmptrap receiver ip
        snmptrap_hostsess = createWanemCliSession()
        snmptrap_ip = self.wanem_datapath_ip
        self.configureSnmpTrapReceiver(self.sp1, snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.removeSnmpTrapReceiver(self.sp1)
