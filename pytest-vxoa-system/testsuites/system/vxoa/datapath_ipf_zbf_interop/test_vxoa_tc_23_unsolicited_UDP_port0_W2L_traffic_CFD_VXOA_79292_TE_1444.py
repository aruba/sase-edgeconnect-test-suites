import re
import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.ipf_zbf_interop_TE_1250,
    pytest.mark.test_vxoa_tc_23_unsolicited_UDP_port0_W2L_traffic_CFD_VXOA_79292_TE_1444
]
class testVxoaTc23UnsolicitedUdpPort0W2LTrafficCfdVxoa79292Te1444(SystemVxoaIpfZbfInterOp, FlowsHelpers, TestCase):
    """
    TE-1444: Unsolicited UDP port 0 traffic from WAN to LAN and generic NMAP probe
    author:     Pavan

    Topology:
                SQA-AUTO4-wanem  [eth2 ] ------------------------wan0 SQA-AUTO4-ECVB lan0------------------------eth1 SQA-AUTO4-tgb

               In the topology above install utilities  hping3 and nmap on the WANEM

    Testcase:
            1. Add missing coverage for port 0 UDP W2L probes using hping from wanem (specific test case)
            2.do a nmap scan for all udp ports i.e 0-65535 from wanem  (generic probe test)


    Test steps:

            1.on DUT baseline drop stats using tunbug l1 followed by tunbug l2

                        skumar-ecvc # tunbug l1
                        skumar-ecvc # tunbug l2

                        Delta (current-baseline) packet loss summary:
                          No internal packet loss

            2.From WANEM execute hping as below :-

                        [root@skumar-wanem ~]# hping3 -2 <redacted-ip> -p 0 -c 5 -s 40000
                        HPING <redacted-ip> (eth3 <redacted-ip>): udp mode set, 28 headers + 0 data bytes

                        --- <redacted-ip> hping statistic ---
                        5 packets transmitted, 0 packets received, 100% packet loss
                        round-trip min/avg/max = 0.0/0.0/0.0 ms

            3.Verify for packet drop stats on DUT, check if it shows “Rx UDP rouge packet” count as 5 as shown below

                        skumar-ecvc # tunbug l2

                        Delta (current-baseline) packet loss summary:
                        Rx UDP rogue packet               :            5

            4.Verify in list of recent an active flows that ended or started in last 5 mins do not show any UDP port 0  flows against the DUT

    CFD: VXOA-79292- Allowing unsolicited incoming transit traffic sourced from WAN side with UDP destination port 0
    Supported VXOA version: NA
    Feature:                IPF, ZBF
    Keyword:                IPF, ZBF
    Category/Group:         ipf_zbf_interop_TE_1250
    """
    def init(self):

        # self.ping_pkt_len_exp = '64'
        # self.ping_pkt_len_list = ['56']
        # self.pkt_len_list = ['64']
        # self.default_wan0_mtu = '1500'

        self.dst_ip = self.tb_params.get('TGB-ETH1')
        self.dst = self.tb_params.get('TGB-ETH1').split(".")[:3]
        self.dst.append("0")
        self.dst_subnet=(".").join(self.dst)
        self.src_ip = self.tb_params.get('WANEM-ETH2')
        self.src = self.tb_params.get('WANEM-ETH2').split(".")[:3]
        self.src.append("0")
        self.src_subnet=(".").join(self.src)
        self.port = 0
        self.prot = "udp"
        self.pkt_count = 5
        self.pt_tunnel = "test1_pt"
        self.pt_tunnel2 = "test2_pt"
        self.fCli = FlowsCli()

        self.tgb_name = self.tb_params['PORTAL_ACCOUNT'] + '-TGB'
        self.tgb_sess = createSpecificTgInfos(self.tgb_name, 'full')

        self.wanem = self.wanem_session
        self.tgb = self.tgb_sess[0]['tgsess']


    def test_vxoa_tc_23_unsolicited_UDP_port0_W2L_traffic_CFD_VXOA_79292_TE_1444(self):

        self.step.genStep("Setup the deployment page of DUT with Stateful mode")
        self.update_deployment_profile(sp=self.sps[1], fwmode_update=True, interfaces=['wan0'], fwmodes=["Stateful"])

        self.step.genInfo("Baseline drop stats using tunbug l1 followed by tunbug l2 on DUT")
        self.spsessions[1].execute('tunbug l1')

        self.step.genInfo("send hping3 traffic from WANEM to DUT")
        self.hping_cmd = f"hping3 -2 {self.dst_ip} -p {self.port} -c {self.pkt_count} -s 40000"
        self.step.genStep("Execute hping command on WANEM: %s" % self.hping_cmd)
        self.wanem_session.execute(self.hping_cmd)
        time.sleep(10)

        self.step.genStep("Verify for packet drop stats on DUT, check if it shows “Rx UDP rogue packet” count as 5")
        result_after = self.spsessions[1].execute('tunbug l2')
        rouge_pkt_after = re.findall("Rx UDP rogue packet\s+:\s+(\d+)", result_after)
        assert_true(int(rouge_pkt_after[0]) == self.pkt_count, f"rouge packets are not incrementing to {self.pkt_count} as expected, CFD VXOA-79292 TE-1444 failed")

        self.step.genStep("Get flow details from appliance DUT and check for UDP port 0 flows")
        flows = applianceGetBySp(RestURL.FLOWS_LAST5, self.sps[1])['flows']

        if len(flows) == 0:
            self.step.genInfo("traffic with udp port 0 is not present in the flow table")
            return
        elif len(flows) > 0:
            found_flow = \
                [x for x in flows if 0 in (x[17] or x[10]) and 'udp' in x[26] and sorted(
                    [self.tb_params['WANEM-ETH2'], self.dst_ip]) == sorted([x[9], x[16]])][0]
            self.step.genStep("Found %s unexpected flows" % len(flows))
            assert_true(len(found_flow) >= 1, "Flow found for hping3 traffic with udp port 0, CFD VXOA-79292 TE-1444 failed")


    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("restore the deployment page of DUT ")
        self.update_deployment_profile(sp=self.sps[1], fwmode_update=True, interfaces=['wan0'], fwmodes=["AllowAll"])


