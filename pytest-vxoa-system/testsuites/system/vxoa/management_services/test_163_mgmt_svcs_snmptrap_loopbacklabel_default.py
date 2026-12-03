import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_snmptrap,
    pytest.mark.test_163_mgmt_svcs_snmptrap_loopbacklabel_default
]
class TestMgmtSvcsSnmptrapLoopbackLabelDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-59789: Testcase to Verify SNMP Trap with labeled loopback interface in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_163_mgmt_svcs_snmptrap_loopbacklabel_default(self):
        self.add_loopback(sps=[self.sp1], interface=self.loopbackint,
                          ip=self.loopbackip, mask=self.loopbackmask, label=self.loopbacklabelname)
        loopback_network = re.search(r'\d+.\d+', self.loopbackip).group() + ".0.0/16"

        self.updateMGMTServices(self.sp1['name'], snmpd=self.loopbacklabelname)
        self.source_ip = self.loopbackip
        appliancesess = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.sp1['name']))

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.tg_server['mgmt_addr']
        self.configureSnmpTrapReceiver(self.sp1, self.snmptrap_ip)
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySnmpTrapMgmtSvc(appliancesess, snmptrap_hostsess))

        snmptrap_hostsess = self.tg_server['tgsess']
        self.snmptrap_ip = self.local_tg2_dpip
        snmptrap_hostsess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan0))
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

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], snmpd="any")
        self.remove_loopback(sps=[self.sp1], interface=self.loopbackint)
        self.removeSnmpTrapReceiver(self.sp1)