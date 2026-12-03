import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_mcafee_same_service_load_balance
]
class Test3rdPartyIpsecMcafeeSameServiceLoadBalance(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-48187: Configure same service for McAfee tunnels; ensure loadbalancing per flow works as expected.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[1]  # sha256
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_dh = self.ike_dh_data[0]  # 2
        self.ike_lifetime = self.ike_lifetime_data[0]  # 1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  # 300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  # 5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.drive_data['public_ip']
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[1]  # sha256
        self.ipsec_encryption = self.ipsec_encryption_data[3]  # aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[2]  # 2
        self.ipsec_replay = self.ipsec_replay_data[0]  # 1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  # 480
        self.service = [self.drive_data['service'][0], self.drive_data['service'][0]]

        self.local_ip = [self.tb_params['ecv1-wan0-ip'], self.tb_params['ecv1-wan0-sub-ip']]
        self.remote_ip = self.drive_data['mcafee_remote_ip']

    def test_3rdpartyipsec_mcafee_same_service_load_balance(self):
        self.systemVxoa3rdPartyIpsecTemp()

    def sendFlows(self):
        self.step.genStep("Send 2 flows to the same domain name: curl --limit-rate 1B -k -L %s." % self.domain_name)
        self.tg['tgsess'].execute("nohup curl --limit-rate 1B -k -L %s &" % self.domain_name)
        self.tg['tgsess'].execute("nohup curl --limit-rate 1B -k -L %s &" % self.domain_name)
        self.step.genInfo("Sleep 3 seconds.")
        time.sleep(3)

    def before(self):
        self.pt_tunnel = list(self.drive_data['pt_tunnel'][:2])

    def runFlowTest(self):
        flag_flow1 = False
        flag_flow2 = False
        for i in range(10):
            self.step.genStep("Loop #%s." % i)
            self.sendFlows()

            for tunnel in self.pt_tunnel:
                self.route_wan_routing = tunnel
                flag_flow1 = self.verifyFlowDetail(count=2, index=0)
                if flag_flow1: break
            if flag_flow1 == False:
                self.step.genStep("The first flow is not as expected.")
                self.abortFlows()
                time.sleep(10)
                continue
            else:
                self.step.genStep("The first flow is as expected.")
            tunnels = list(self.pt_tunnel)
            tunnels.remove(tunnel)
            self.route_wan_routing = tunnels[0]
            flag_flow2 = self.verifyFlowDetail(count=2, index=1)
            self.abortFlows()

            if flag_flow2:
                self.step.genStep("The second flow is as expected.")
                break
            else:
                self.step.genStep("The second flow is not as expected.")
                time.sleep(10)
                continue
        assert_true(flag_flow1 and flag_flow2)