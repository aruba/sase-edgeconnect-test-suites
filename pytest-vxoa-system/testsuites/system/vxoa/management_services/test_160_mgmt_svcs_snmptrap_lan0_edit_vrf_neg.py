import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_160_mgmt_svcs_snmptrap_lan0_edit_vrf_neg
]
class TestMgmtSvcsSnmptrapLan0NonDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59786: Testcase to Verify SNMP Trap with changing the VRF on the interface it was assigned.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_160_mgmt_svcs_snmptrap_lan0_edit_vrf_neg(self):
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
        self.updateMGMTServices(self.sp1['name'], snmpd="lan0")
        self.source_ip = self.spb_lan0

        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.remote_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        self.interfaces = ["lan0"]
        self.labels = ["Data"]
        self.vrfs = ["red"]

        self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, only_vrf_update=True, vrfs=self.vrfs)
        self.update_deployment_profile_vrf(self.sp2, interfaces=self.interfaces, only_vrf_update=True, vrfs=self.vrfs)
        time.sleep(180)

        self.updateMGMTServices(self.sp1['name'], snmpd="lan0")
        time.sleep(60)
        snmptrap_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.snmptrap_ip = self.remote_tg1_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces,
                                           vrfs=['blue'], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=self.interfaces,
                                           vrfs=['blue'], only_vrf_update=True)
        self.removeSnmpTrapReceiver(self.sp1)

