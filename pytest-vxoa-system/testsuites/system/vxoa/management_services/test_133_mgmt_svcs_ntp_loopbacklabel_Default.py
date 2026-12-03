import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.test_133_mgmt_svcs_ntp_loopbacklabel_default
]
class TestMgmtSvcsNTPLoopbackLabelDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-60343: Testcase to Verify ntp with source interface as loopback label in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_133_mgmt_svcs_ntp_loopbacklabel_default(self):
        self.add_loopback(sps=[self.sp1], interface=self.loopbackint,
                          ip=self.loopbackip, mask=self.loopbackmask, label=self.loopbacklabelname)
        loopback_network = re.search(r'\d+.\d+', self.loopbackip).group() + ".0.0/16"

        self.updateMGMTServices(self.sp1['name'], ntpd=self.loopbacklabelname)
        self.process_ipaddr = self.loopbackip
        self.process_port = '123'
        resp = self.getNTPdetails(self.sp1)
        self.origNTP, self.origDatetime, self.origzone = str(resp[0]), str(resp[1]), str(resp[2])

        # Configure ntp on tgb management ip
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.tg_server['mgmt_addr']))

        # Configure ntp via lan0 interface, configure tgb-eth1 as ntp ip
        ntp_hostsess = self.tg_server['tgsess']
        ntp_hostsess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan1))
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.local_tg2_dpip))

        # Configure ntp via wan0 interface, configure wanem-eth2 as ntp ip
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.wanem_datapath_ip))

        #Configure ntp via wan0 interface, configure tgd-eth1 as ntp ip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg2_dpip))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], ntpd="any")
        self.remove_loopback(sps=[self.sp1], interface=self.loopbackint)
        self.configureNTP(self.sp1, self.origNTP, self.origDatetime, self.origzone)


