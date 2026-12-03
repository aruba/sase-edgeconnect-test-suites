import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *
import re

pytestmark = [
    pytest.mark.systemtest_03_tun_in_tun_verify_link_flap_on_vti_ipsec_underlay,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_03_tun_in_tun_verify_link_flap_on_vti_ipsec_underlay(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Tunnel in Tunnel link flap
    Description:flap the vti interface and other wan0,bgp interfaces and verify vti tunnel gets re-established .
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1. configure vti, bgp, wan0 interface to down and up state
        2. verify tunnels are re-established
        3. verify traffic between tga1 and tgb1
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1","SQA-AUTO14-ECVB1"]
        self.vr_names = ["SQA-AUTO14-VR1", "SQA-AUTO14-VR2"]
        self.overlay_name = "Tunnel_In_Tunnel"
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.traffic_type = "ping"

    def test_03_tun_in_tun_verify_link_flap_on_vti_ipsec_underlay(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep("verify link flap on main interface")
        self.step.genStep('flap wan0 interface in ecva1')
        self.spsessions[1].execute("interface wan0 shutdown")
        self.spsessions[1].execute("no interface wan0 shutdown")
        time.sleep(80)
        self.step.genStep("send icmp traffic between tga1 and tgb1")
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.dest_ip],sps=self.sps[0])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"],self.expected_tunnel)
        self.step.genStep('flap vti and tunnel interface')
        output = self.spsessions[1].execute("show tunnel summary")
        tunnel = re.findall(r'bondedTunnel_\d+', output)
        # logger.info(tunnel[0])
        self.spsessions[1].execute("interface tunnel " + tunnel[0] + " admin down")
        self.spsessions[1].execute("interface tunnel " + tunnel[0] + " admin up")
        time.sleep(80)
        self.step.genStep("verify ping to tgb1 after tunnel interface flap")
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.dest_ip],sps=self.sps[0])
        logger.info(flow_details[0]['General']["Route"]["Tx Action"])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"],self.expected_tunnel)
        self.step.genStep('flap bgp')
        self.spsessions[1].execute("bgp disable")
        self.spsessions[1].execute("bgp enable")
        self.step.genStep("verify ping to tgb1 after bgp flap")
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.tb_para["TGB1-ETH1"]],sps=self.sps[0])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"],self.expected_tunnel)
        self.step.genStep('verify Rx Action in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["Rx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Rx Action"], self.expected_tunnel)
        self.step.genStep('verify WAN routing in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["WAN routing"]))
        assert_equal(flow_details[0]['General']["Route"]["WAN routing"], self.expected_tunnel)


    def tearDown(self):
        try:
            #self.tearDown_Case()
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)