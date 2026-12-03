import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_syslog,
    pytest.mark.test_049_mgmt_svcs_syslog_default_to_nondefault
]
class TestMgmtSvcsSyslogDefaulttoNondefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57596: Testcase to Verify Syslog with lan interface in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_049_mgmt_svcs_syslog_default_to_nondefault(self):
        self.updateMGMTServices(self.sp1['name'], syslogd="lan1")
        self.process_ipaddr = self.spb_lan1
        self.process_port = '514'

        self.step.genStep('Verify with syslog collector as tg management ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.tg_server['mgmt_addr']
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.step.genStep('Verify with syslog collector as tg-eth1 ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.local_tg2_dpip
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.step.genStep('Verify with syslog collector as wanem ip')
        self.syslog_hostsess = createWanemCliSession()
        self.syslog_ip = self.wanem_datapath_ip
        # Add route for appliance lan1 network on wanem
        lan1_network = re.search(r'\d+.\d+.\d+', self.spb_lan1).group() + ".0/24"
        self.syslog_hostsess.execute("route add -net %s gw %s" % (lan1_network, self.spb_wan0))
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.step.genStep('Verify with syslog collector as remote tg-eth1 ip')
        self.syslog_hostsess = self.tg_client['tgsess']
        self.syslog_ip = self.remote_tg2_dpip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[2]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[2]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        time.sleep(90)
        self.step.genStep('Verify with syslog collector as tg-eth1 ip')
        self.syslog_hostsess = self.tg_server['tgsess']
        self.syslog_ip = self.local_tg2_dpip
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

        self.step.genStep('Verify with syslog collector as remote tg-eth1 ip')
        self.syslog_hostsess = self.tg_client['tgsess']
        self.syslog_ip = self.remote_tg2_dpip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifySyslog(self.sp1, self.syslog_hostsess, self.syslog_ip))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], syslogd="any")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[2]],
                                           vrfs=["Default"], only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.dep_interfaces[2]],
                                           vrfs=["Default"], only_vrf_update=True)
        self.removeSyslog(self.sp1, self.syslog_ip)
