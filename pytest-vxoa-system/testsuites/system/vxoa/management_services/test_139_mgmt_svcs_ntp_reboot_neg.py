import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_ntp,
    pytest.mark.test_139_mgmt_svcs_ntp_reboot_neg
]
class TestMgmtSvcsNTPRebootNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-60348: Testcase to Verify ntp with rebooting the appliances.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_139_mgmt_svcs_ntp_reboot_neg(self):
        self.updateMGMTServices(self.sp1['name'], add_label=True, ntpd=self.dep_labels[1])
        self.process_ipaddr = self.spb_lan0
        self.process_port = '123'
        resp = self.getNTPdetails(self.sp1)
        self.origNTP, self.origDatetime, self.origzone = str(resp[0]), str(resp[1]), str(resp[2])

        # Configure ntp on tgb management ip

        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.tg_server['mgmt_addr'], verify_flow=False))

        # Configure ntp via lan0 interface, configure tgb-eth1 as ntp ip
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.local_tg1_dpip))

        # Configure ntp via wan0 interface, configure wanem-eth2 as ntp ip
        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.wanem_datapath_ip, verify_flow=False))

        # Configure ntp via wan0 interface, configure tgd-eth1 as ntp ip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg1_dpip))
        ntp_status = self.get_ntp_status(self.sp1)
        ntp_server_ips_before = [*ntp_status]
        self.rebootAppliance(self.sp1['name'])
        ntp_status = self.get_ntp_status(self.sp1)
        ntp_server_ips_after = [*ntp_status]

        assert(len(ntp_server_ips_before) == len(ntp_server_ips_after),
               "Error: ntp server config is not same after reboot")
        for ip in ntp_server_ips_before:
            assert_true(ip in ntp_server_ips_after, "Erorr: NTP server %s is not present" % ip)


        # Configure ntp on tgb management ip

        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.tg_server['mgmt_addr'], verify_flow=False))

        # Configure ntp via lan0 interface, configure tgb-eth1 as ntp ip
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.local_tg1_dpip))

        # Configure ntp via wan0 interface, configure wanem-eth2 as ntp ip
        assert_false(self.verifyNTPMgmtSvc(self.sp1, self.wanem_datapath_ip, verify_flow=False))

        # Configure ntp via wan0 interface, configure tgd-eth1 as ntp ip
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNTPMgmtSvc(self.sp1, self.remote_tg1_dpip))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], ntpd="any")
        self.configureNTP(self.sp1, self.origNTP, self.origDatetime, self.origzone)
