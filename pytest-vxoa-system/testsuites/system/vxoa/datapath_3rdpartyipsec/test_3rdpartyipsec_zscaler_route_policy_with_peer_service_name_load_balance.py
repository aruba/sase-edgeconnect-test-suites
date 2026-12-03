import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_route_policy_with_peer_service_name_load_balance
]
class Test3rdPartyIpsecZscalerRoutePolicyWithPeerServiceNameLoadBalance(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42535: Create two tunnels using same peer name; use this peer/service name in route policy and loadbalance; verify Internet traffic load balance over these two tunnels.

    author: yizhang
    """
    def init(self):
        self.route_priority = '10'
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = [self.public_ip[0], self.public_ip[0]]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null
        self.service = [self.drive_data['service'][0], self.drive_data['service'][0]]

    def addRoutePolicy(self):
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match matchstr either_dns:*baidu.com")
        self.spsessions[0].execute("route-map map1 10 set peer-balance %s if-down pass-through" % self.service[0])

    def sendFlows(self):
        self.step.genStep("Send 2 flows to the same domain name: curl --limit-rate 1B -k -L %s." % self.domain_name)
        self.tg['tgsess'].execute("nohup curl --limit-rate 1B -k -L %s &" % self.domain_name)
        self.tg['tgsess'].execute("nohup curl --limit-rate 1B -k -L %s &" % self.domain_name)
        self.step.genInfo("Sleep 3 seconds.")
        time.sleep(3)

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

    def before(self):
        self.pt_tunnel = self.drive_data['pt_tunnel'][:2]

    def test_3rdpartyipsec_zscaler_route_policy_with_peer_service_name_load_balance(self):
        self.systemVxoa3rdPartyIpsecTemp()

    def restore(self):
        deleteRoutePolicies(self.spsessions[0])
