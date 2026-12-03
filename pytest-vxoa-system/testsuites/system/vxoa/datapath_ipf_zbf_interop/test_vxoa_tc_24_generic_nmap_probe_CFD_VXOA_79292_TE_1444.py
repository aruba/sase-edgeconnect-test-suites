import re
import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.ipf_zbf_interop_TE_1250,
    pytest.mark.test_vxoa_tc_24_generic_nmap_probe_CFD_VXOA_79292_TE_1444
]
class testVxoaTc24GenericNmapProbeCfdVxoa79292Te1444(SystemVxoaIpfZbfInterOp, FlowsHelpers, TestCase):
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

            2.Do a generic port sweep for all UDP ports from 0-65535 using the nmap tool as fool as follows ,
            the entire scan would take between 15-20 mins

                        nmap -sU -Pn -p 0-65535 -T 5 -r <redacted-ip> -S <redacted-ip>

            3.After the scan is complete check the drop stats in DUT using tunbug l2

                        skumar-ecvc # tunbug l2

                        Delta (current-baseline) packet loss summary:
                        WAN harden/SFW drop               :            <should be non-zero in 1000s>
                        Rx UDP rogue packet               :            1
            4.Verify in list of recent an active flows that ended or started in last 1 hr do not show any UDP  flows  with SIP and DIP as <redacted-ip> and <redacted-ip> respectively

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
        self.filename = "/tmp/nmap_udp_scan_result.txt"



    def test_vxoa_tc_24_generic_nmap_probe_CFD_VXOA_79292_TE_1444(self):

        self.step.genStep("Setup the deployment page of DUT with Stateful mode")
        self.update_deployment_profile(sp=self.sps[1], fwmode_update=True, interfaces=['wan0'], fwmodes=["Stateful"])

        self.step.genInfo("Baseline drop stats using tunbug l1 followed by tunbug l2 on DUT")
        self.spsessions[1].execute('tunbug l1')
        self.spsessions[1].execute('tunbug l2')

        cmd_list = ['cat ' + self.filename, '> ' + self.filename, 'cat ' + self.filename]
        for cmd in cmd_list:
            self.step.genInfo("Executing cleanup command on WANEM: %s" % cmd)
            self.wanem_session.execute(cmd)

        self.step.genInfo("Do a generic port sweep for all UDP ports from 0-65535 using the nmap tool on wanem")
        self.nmap_cmd = f"nohup nmap -sU -Pn -p 0-65535 -T 5 -r {self.dst_ip} -S {self.src_ip} > {self.filename}  2>&1 &"
        self.wanem_session.execute(self.nmap_cmd)
        self.step.genStep("Execute nmap command on WANEM: %s" % self.nmap_cmd)

        for i in range (30):
            self.step.genInfo("Checking if nmap scan is completed, wait time %s of max 30 mins" % (i+1))
            time.sleep(60)
            check_cmd = f"grep 'Nmap done' {self.filename}"
            result_check = self.wanem_session.execute(check_cmd)
            if "Nmap done" in result_check:
                self.step.genInfo("Nmap scan is completed")
                break

        self.step.genInfo("Fetch the nmap scan result")
        fetch_cmd = f"cat {self.filename}"
        result_fetch = self.wanem_session.execute(fetch_cmd)
        self.step.genInfo(" nmap results are : %s   " % result_fetch)

        self.step.genStep("Verify for packet drop stats on DUT, check if it shows “Rx UDP rogue packet” count as 5")
        result_after = self.spsessions[1].execute('tunbug l2')
        drop_pkt_after = re.findall("WAN harden/SFW drop\s+:\s+(\d+)", result_after)
        assert_true(int(drop_pkt_after[0]) >= 1000, f"dropped  packets are not incrementing  as expected, CFD VXOA-79292 TE-1444 failed")

        self.step.genStep("Get flow details from appliance DUT and check for UDP  flows")
        flows = applianceGetBySp(RestURL.FLOWS_LAST5, self.sps[1])['flows']
        # flows = applianceGetBySp("flows?filter=all&uptime=last1hr&&&&&&&&&&", self.sps[1])['flows']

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
        cmd_list = ['cat ' + self.filename, '> ' + self.filename, 'cat ' + self.filename]
        for cmd in cmd_list:
            self.step.genInfo("Executing cleanup command on WANEM: %s" % cmd)
            self.wanem_session.execute(cmd)
        self.step.genStep("Testcase TearDown")
        self.step.genStep("restore the deployment page of DUT ")
        self.update_deployment_profile(sp=self.sps[1], fwmode_update=True, interfaces=['wan0'], fwmodes=["AllowAll"])


