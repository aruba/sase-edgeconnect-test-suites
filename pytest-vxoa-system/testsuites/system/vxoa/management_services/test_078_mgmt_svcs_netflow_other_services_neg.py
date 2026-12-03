import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.test_078_mgmt_svcs_netflow_other_services_neg
]
class TestMgmtSvcsNetflowOtherServicesNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57629: Testcase to Verify Netflow and IPFIX is not affected by changing the src interface of other management services.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']


    def test_078_mgmt_svcs_netflow_other_services_neg(self):
        # configure netflow collector
        # start netflow capture on collector
        # start traffic on TGs
        # verify netflow dump on tg

        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.process_ipaddr = '0.0.0.0'

        self.step.genStep('Verify with netflow collector at tg management ip')
        self.nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.tg_server['mgmt_addr']
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(self.nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at tg-eth1')
        self.nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.local_tg2_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(self.nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at wanem')
        self.nfcollector_hostsess = createWanemCliSession()
        self.nfcollector_ip = self.wanem_datapath_ip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(self.nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at remote tg-eth1')
        self.nfcollector_hostsess = self.tg_client['tgsess']
        self.nfcollector_ip = self.remote_tg2_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_false(self.verifyNetflowMgmtSvc(self.nfcollector_hostsess, verify_flow=False))

        self.updateMGMTServices(self.sp1['name'], syslogd="lan0", node="any",
                                ntpd="lan2", snmpd="wan0", sshd="any")

        self.step.genStep('Verify with netflow collector at tg management ip again')
        self.nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.tg_server['mgmt_addr']
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(self.nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at tg-eth1 again')
        self.nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.local_tg2_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(self.nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at wanem again')
        self.nfcollector_hostsess = createWanemCliSession()
        self.nfcollector_ip = self.wanem_datapath_ip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(self.nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at remote tg-eth1 again')
        self.nfcollector_hostsess = self.tg_client['tgsess']
        self.nfcollector_ip = self.remote_tg2_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_false(self.verifyNetflowMgmtSvc(self.nfcollector_hostsess, verify_flow=False))



    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any", node="any",
                                ntpd="any", snmpd="any", sshd="any", syslogd="any")
        self.removeNetflowCollector(self.sp1)

