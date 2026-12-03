import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.test_042_mgmt_svcs_syslog_loopbacklabel_nondefault
]
class TestMgmtSvcsSyslogLoopbackDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57604: Testcase to Verify Syslog with labeled loopback interface in non-default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_042_mgmt_svcs_syslog_loopbacklabel_nondefault(self):
        self.add_loopback(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip,
                          mask=self.loopbackmask, label=self.loopbacklabelname, vrf=self.dep_vrfs[1])
        loopback_network = re.search(r'\d+.\d+', self.loopbackip).group() + ".0.0/16"

        self.updateMGMTServices(self.sp1['name'], add_label=True, syslogd=self.loopbacklabelname)
        self.process_ipaddr = self.loopbackip
        self.process_port = '514'

        self.step.genStep('Verify with syslog collector as tg management ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.tg_server['mgmt_addr']
        assert_false(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as tg-eth1 ip')
        self.syslog_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.syslog_ip = self.local_tg1_dpip
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.step.genStep('Verify with syslog collector as wanem ip')
        self.syslog_hostsess = createWanemCliSession()
        self.syslog_ip = self.wanem_datapath_ip
        self.syslog_hostsess.execute("route add -net %s gw %s" % (loopback_network, self.spb_wan0))
        assert_false(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip, verify_flow=False))

        self.step.genStep('Verify with syslog collector as remote tg-eth1 ip')
        self.syslog_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.syslog_ip = self.remote_tg1_dpip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.remove_loopback(sps=[self.sp1], interface=self.loopbackint)
        self.removeSyslog(self.sp1, self.syslog_ip)