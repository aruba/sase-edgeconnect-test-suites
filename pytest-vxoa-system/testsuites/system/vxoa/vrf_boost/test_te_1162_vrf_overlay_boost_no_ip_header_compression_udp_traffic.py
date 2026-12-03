import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_overlay_boost,
    pytest.mark.vrf_overlays_boosts_common,
    pytest.mark.test_te_1162_vrf_overlay_boost_no_ip_header_compression_udp_traffic
]
class TestTe1162VrfOverlayBoostNoIpHeaderCompressionUdpTraffic(SystemVxoaVrfBoostPerOverlayTemp, FlowsHelpers, TestCase):
    """
    Automate VXOA-55806 VRF - with boost enabled but with IP Header Compression disabled, udp flows fail with invalid checksums
    author: lab_user 
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        udp_opt = {}
        udp_opt['Map Name'] = 'map1'
        udp_opt['Priority in Map'] = 'default'
        udp_opt['Network Memory'] = 'Balanced'
        udp_opt['Payload Compression'] = 'Yes'

        self.flow_test = {"udp": {"opt": udp_opt, "route":{}}}
        self.tgs = createSpecificTgInfos(["tga1", "tgb1"], params_match_rule='full')  # This name is from Components section

    def before(self):
        output = self.spsessions[0].execute("show opt-map map1 stats")
        assert_false('Priority 20000:' in output)

        self.spsessions[0].execute("opt map1 65535 set header disable")
        self.spsessions[0].execute("wr m")

        sp_ver = getApplianceVersion(self.spsessions[0], "first_3d_int")
        if sp_ver >= 816 or sp_ver == 0:
            self.flow_test['udp']['opt']['Header Compression'] = 'No'

    def send_Verify_Traffic(self, server_tg, client_tg, port, protocol='udp', opt={}, route={}):
        self.spsessions[0].execute("active-flows reset-all")
        self.step.genStep("Start %s traffic testing." % protocol)
        #sendTrafficsOnPortsByIperf(server_tg, client_tg, port, protocol=protocol)
        # server - start the iperf on server in UDP mode.
        port = port[0]
        fName = "nohup_%s.out" % port
        server_tg['tgsess'].execute("cat /dev/null > %s" % fName)
        server_tg['tgsess'].execute("nohup iperf -s -u -p %s > %s &" % (port, fName))

        time.sleep(2)
        # client - start the iperf on client in UDP mode.
        fName = "nohup_%s.out" % port
        server_ip = server_tg['datapath_ip']
        bw = '1M'
        duration = 20
        client_tg['tgsess'].execute("cat /dev/null > %s" % fName)
        client_tg['tgsess'].execute(
                "nohup iperf -c %s -u -b %s -p %s -t %d > %s &" % (server_ip, bw, port, duration, fName))

        time.sleep(duration)

        output = client_tg['tgsess'].execute("cat %s" % fName)
        result = re.search("([0-9]+)/([ 0-9]+)", output)
        assert_true(result, "All packets are not received")
        total_sent = result.group(2)
        lost_reported_client = result.group(1)
        logging.info("Total packets sent: %s" % total_sent)
        logging.info("Total lost packets reported by client: %s" % lost_reported_client)

        output = server_tg['tgsess'].execute("cat %s" % fName)
        result = re.search("([0-9]+)/([ 0-9]+)", output)
        assert_true(result, "All packets are not received")
        total_received = result.group(2)
        lost_reported_server = result.group(1)
        logging.info("Total packets received: %s" % total_sent)
        logging.info("Total lost packets reported by server: %s" % lost_reported_server)

        assert_true(int(total_sent) * 1.1 > int(total_received) > int(total_sent) * 0.9, "Packets received on server side ")
        # Also, when it fails, if you capture packets on the server side, packets will have udp checksum failed if issue is VXOA-55806

        time.sleep(10)
        ports = [port]
        if len(opt) > 0:
            self.step.genStep("Get flow details - Optimization section.")
            details = None
            is_ok = True
            for i in range(10):
                is_ok = True
                flow_details = self.getFlowDetailRestByIPOthers(col=17, val=ports[0], ips=self.ips, other_app="no")
                if "Optimization" in list(flow_details['General'].keys()):
                    details = flow_details['General']['Optimization']
                if "Optimization" in list(flow_details.keys()):
                    details = flow_details['Optimization']['Optimization']
                self.step.genStep("Verify option values are correct.")
                for opt_key, opt_value in opt.items():
                    self.step.genInfo(
                        "Key:%s, Expect value:%s, Actual value:%s" % (opt_key, opt_value, details[opt_key]))
                    if details[opt_key] == opt_value:
                        continue
                    else:
                        is_ok = False
                        break
                if is_ok:
                    break
                else:
                    time.sleep(10)
            for opt_key, opt_value in opt.items():
                assert_true(details[opt_key] == opt_value, "Key:%s, Expected value:%s, Actual value:%s" %
                                  (opt_key, opt_value, details[opt_key]))
        abortSendTrafficsByIperf(server_tg, client_tg)
        self.spsessions[0].execute("active-flows reset-all")

    def test_te_1162_vrf_overlay_boost_no_ip_header_compression_udp_traffic(self):
        self.systemVxoaVrfBoostPerOverlayTemp()

    def tearDown_Case(self):
        self.spsessions[0].execute("opt map1 65535 set header enable")
        self.spsessions[0].execute("wr m")
