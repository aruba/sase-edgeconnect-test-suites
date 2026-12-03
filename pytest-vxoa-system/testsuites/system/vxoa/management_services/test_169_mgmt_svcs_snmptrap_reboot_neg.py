import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_169_mgmt_svcs_snmptrap_reboot_neg
]
class TestMgmtSvcsSnmptrapRebootNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59792: Testcase to Verify SNMP Trap with reboot.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']
        self.interfaces = ["lan0"]
        self.labels = ["Data"]
        self.vrfs = ["blue"]

    def test_169_mgmt_svcs_snmptrap_reboot_neg(self):
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
        self.updateMGMTServices(self.sp1['name'], add_label=True, snmpd="Data")
        self.source_ip = self.spb_lan0

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_false(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.local_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        snmptrap_hostsess = createWanemCliSession()
        self.snmptrap_ip = self.wanem_datapath_ip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_false(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.remote_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        self.rebootAppliance(self.sp1['name'])
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_false(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.local_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        snmptrap_hostsess = createWanemCliSession()
        self.snmptrap_ip = self.wanem_datapath_ip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_false(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))

        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.remote_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.removeSnmpTrapReceiver(self.sp1)