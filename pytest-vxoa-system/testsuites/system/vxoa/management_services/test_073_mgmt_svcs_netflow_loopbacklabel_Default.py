import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.test_073_mgmt_svcs_netflow_loopbacklabel_default
]
class TestMgmtSvcsNetflowLoopbackLabelDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57624: Testcase to Verify Netflow and IPFIX with labeled loopback interface in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_073_mgmt_svcs_netflow_loopbacklabel_default(self):
        # configure netflow collector
        # start netflow capture on collector
        # start traffic on TGs
        # verify netflow dump on tg
        self.add_loopback(sps=[self.sp1], interface=self.loopbackint,
                          ip=self.loopbackip, mask=self.loopbackmask, label=self.loopbacklabelname)
        loopback_network = re.search(r'\d+.\d+', self.loopbackip).group() + ".0.0/16"

        self.updateMGMTServices(self.sp1['name'], netflowd=self.loopbacklabelname)
        self.process_ipaddr = self.loopbackip

        self.step.genStep('Verify with netflow collector at tg management ip')
        nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.tg_server['mgmt_addr']
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

        self.step.genStep('Verify with netflow collector at tg-eth1')
        nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.local_tg2_dpip
        nfcollector_hostsess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan0))
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

        self.step.genStep('Verify with netflow collector at wanem')
        nfcollector_hostsess = createWanemCliSession()
        self.nfcollector_ip = self.wanem_datapath_ip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))


        self.step.genStep('Verify with netflow collector at remote tg-eth1')
        nfcollector_hostsess = self.tg_client['tgsess']
        self.nfcollector_ip = self.remote_tg2_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.remove_loopback(sps=[self.sp1], interface=self.loopbackint)
        self.removeNetflowCollector(self.sp1)

