import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_153_mgmt_svcs_snmptrap_lan0_default
]
class TestMgmtSvcsSnmptrapLan0Default(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59779: Testcase to Verify SNMP Trap with lan interface in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_153_mgmt_svcs_snmptrap_lan0_default(self):
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
        self.updateMGMTServices(self.sp1['name'], snmpd="lan1")
        self.source_ip = self.spb_lan1

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))
        #self.removeSnmpTrapReceiver(self.sp1)

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.local_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))
        #self.removeSnmpTrapReceiver(self.sp1)
        snmptrap_hostsess = createWanemCliSession()
        self.snmptrap_ip = self.wanem_datapath_ip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))
        #self.removeSnmpTrapReceiver(self.sp1)
        snmptrap_hostsess = self.tg_client['tgsess']
        self.snmptrap_ip = self.remote_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))
        self.removeSnmpTrapReceiver(self.sp1)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.removeSnmpTrapReceiver(self.sp1)