import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_151_mgmt_svcs_snmptrap_any_default
]
class TestMgmtSvcsSnmptrapAnyDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59777: Testcase to Verify SNMP Trap with any interface in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_151_mgmt_svcs_snmptrap_any_default(self):
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.source_ip = self.sp1['mgmt_addr']

        # Configure snmptrap receiver on tgb management ip
        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        # configure tgb-eth1 as snmp-trap receiver ip
        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.local_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        # configure wanem-eth as snmp-trap receiver ip
        snmptrap_hostsess = createWanemCliSession()
        self.snmptrap_ip = self.wanem_datapath_ip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        # configure tgd-eth1 as snmp-trap receiver ip
        snmptrap_hostsess = self.tg_client['tgsess']
        self.snmptrap_ip = self.remote_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_false(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))
        self.removeSnmpTrapReceiver(self.sp1)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.removeSnmpTrapReceiver(self.sp1)
