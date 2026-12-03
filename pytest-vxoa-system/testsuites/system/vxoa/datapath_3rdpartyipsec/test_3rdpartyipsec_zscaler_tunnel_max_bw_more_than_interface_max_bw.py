import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_tunnel_max_bw_more_than_interface_max_bw
]
class Test3rdPartyIpsecZscalerTunnelMaxBwMoreThanInterfaceMaxBw(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42510: Configure MAX BW highter the IPSec tunnel interface BW & verify it doesn't exceed interface max BW.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0] #null

        self.pt_tunnel_max_bw_auto = False
        self.pt_tunnel_max_bw = random.randint(110000, 200000) # Interface bw is 100M
        self.route_lan_routing = None
        self.exp_bw = 100000

    def sendFlows(self):
        self.tg['tgsess'].execute(("nohup iperf -c " + lab_credentials.get('ip_0013') + " -u -b 1000M -t 1200 -p %s &") % self.port)
        time.sleep(10)

    def verifyFlowsBw(self):
        loop = 5
        total_bw = 0
        self.step.genStep("Get actual bandwidth for flow every 5 seconds, and calculate the average value.")
        for i in range(loop):
            bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "trafficType", "name": "3", "filter": "3"}, self.sps[0])
            bw = (int(bw['WTX_BYTES'][0][1]) + (int(bw['OHEAD_WTX_BYTES'][0][1]) if 'OHEAD_WTX_BYTES' in bw else 0)) * 8 / 1024
            total_bw = total_bw + bw
            time.sleep(5)
            self.step.genInfo("Loop #%s - bw: %s." % (i + 1, bw))
        self.act_bw = float(total_bw) / loop
        self.step.genInfo("Exp bw: %s, act bw: %s." % (self.exp_bw, self.act_bw))
        #assert_true(self.exp_bw > self.act_bw and (self.exp_bw - self.act_bw) <= float(self.exp_bw) * 0.05)
        self.step.genStep("Verify act_bw is within +1% or -5% tolerance of exp_bw")
        assert_true(self.exp_bw * 1.01 > self.act_bw > self.exp_bw * 0.95, "act_bw is not within +1 or -5% tolerance of exp_bw")

    def test_3rdpartyipsec_zscaler_tunnel_max_bw_more_than_interface_max_bw(self):
        self.systemVxoa3rdPartyIpsecTemp()
