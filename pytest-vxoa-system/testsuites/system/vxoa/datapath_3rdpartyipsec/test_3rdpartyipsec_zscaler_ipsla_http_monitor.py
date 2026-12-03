import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_ipsla_http_monitor
]
class Test3rdPartyIpsecZscalerIpslaHttpMonitor(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42520: Configure IP-SLA http monitor and use remote host over IPSec tunnel for PING; bring IPSec tunnel down during
    PING failure & UP for successful PING. Verify IPSec tunnel goes down during PING monitor failure & stays up during success.

    author: yizhang
    """
    def init(self):
        self.url_valid = "www.google.com"
        self.url_invalid = "www.jkjfkjdkjfdkjfkdjfljls.com"
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def removeIPSLA(self):
        self.step.genStep("Remove all IPSLA.")
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, {}, self.sps[0])

    def addIPSLA(self):
        self.removeIPSLA()
        self.step.genStep("Add an IPSLA with invalid URL.")
        self.spsessions[0].execute("ip-tracking operation %s %s" % (self.ipsla_opr, self.ipsla_opr_attr % self.url_invalid))
        self.spsessions[0].execute("ip-tracking action %s %s" % (self.ipsla_act_up, self.ipsla_act_up_attr))
        self.spsessions[0].execute("ip-tracking action %s %s" % (self.ipsla_act_down, self.ipsla_act_down_attr))
        self.spsessions[0].execute("ip-tracking manager %s %s" % (self.ipsla_mgr, self.ipsla_mgr_attr))

    def updateIPSLA(self):
        self.step.genStep("Update existing IPSLA with valid URL.")
        self.spsessions[0].execute("ip-tracking operation %s %s" % (self.ipsla_opr, self.ipsla_opr_attr % self.url_valid))

    def verifyIPSLAStatus(self, up=True):
        exp_state = 'Up' if up else "Down"
        self.step.genStep("Verify IPSLA becomes %s." % exp_state)
        for i in range(10):
            response = self.spsessions[0].execute("show ip-tracking manager")
            opr_state = re.findall(r'Oper Status:\s+(\S+)', response)[0]
            flag = (opr_state == exp_state)
            if flag: break
            self.step.genInfo("Sleep 5 seconds.")
            time.sleep(5)
        assert_true(flag, "IPSLA was failed to become %s" % exp_state)

    def verifyTunnelStatus(self, status):
        self.step.genStep("Verify tunnel status for %s is %s." % (self.pt_tunnel[0], status))
        for i in range(10):
            response = self.spsessions[0].execute("show tunnel %s brief" % self.pt_tunnel[0])
            if status in response:
                break
            self.step.genInfo("Sleep 5 seconds.")
            time.sleep(5)
        assert_true(status in response)

    def test_3rdpartyipsec_zscaler_ipsla_http_monitor(self):
        self.pt_tunnel = self.drive_data['pt_tunnel'][:1]
        self.ipsla_opr = "OPR_http-monitor_1"
        self.ipsla_opr_attr = "attributes type=http-monitor;http-monitor-url=%s;http-timeout=5;ka=90;up-thresh=2;dn-thresh=3;port-name=wan0"
        self.ipsla_act_down = "DN_ACTION_tun-dn_2"
        self.ipsla_act_down_attr = "attributes type=tun-dn;tun-alias=%s" % self.pt_tunnel[0]
        self.ipsla_act_up = "UP_ACTION_tun-up_3"
        self.ipsla_act_up_attr = "attributes type=tun-up;tun-alias=%s" % self.pt_tunnel[0]
        self.ipsla_mgr = "MGR_http-monitor_4"
        self.ipsla_mgr_attr = "attributes operation=%s;up-action=%s;dn-action=%s;interval=5" % (self.ipsla_opr, self.ipsla_act_up, self.ipsla_act_down)

        self.createPtTunnel()
        self.verifyTunnelUp()

        self.addIPSLA()
        self.verifyIPSLAStatus(False)
        self.verifyTunnelStatus('Up - IP SLA Disabled')

        self.updateIPSLA()
        self.verifyIPSLAStatus(True)
        self.verifyTunnelStatus('Up - Active')

    def restore(self):
        self.removeIPSLA()
