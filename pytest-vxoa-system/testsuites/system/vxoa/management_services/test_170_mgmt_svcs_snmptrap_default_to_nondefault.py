import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_170_mgmt_svcs_snmptrap_default_to_nondefault
]
class TestMgmtSvcsSnmptrapDefaulttoNondefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59793: Testcase to Verify SNMP Trap with lan interface configured to non-default VRF from default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_170_mgmt_svcs_snmptrap_default_to_nondefault(self):
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))
        self.updateMGMTServices(self.sp1['name'], snmpd="lan1")
        self.source_ip = self.spb_lan1

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.local_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        snmptrap_hostsess = createWanemCliSession()
        self.snmptrap_ip = self.wanem_datapath_ip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        snmptrap_hostsess = self.tg_client['tgsess']
        self.snmptrap_ip = self.remote_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[2]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[2]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.local_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        snmptrap_hostsess = self.tg_client['tgsess']
        self.snmptrap_ip = self.remote_tg2_dpip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        snmptrap_hostsess = createWanemCliSession()
        self.snmptrap_ip = self.wanem_datapath_ip
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        assert_false(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess, verify_flow=False))
        self.removeSnmpTrapReceiver(self.sp1)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[2]],
                                           vrfs=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[2]],
                                           vrfs=["Default"], only_vrf_update=True)
        self.removeSnmpTrapReceiver(self.sp1)