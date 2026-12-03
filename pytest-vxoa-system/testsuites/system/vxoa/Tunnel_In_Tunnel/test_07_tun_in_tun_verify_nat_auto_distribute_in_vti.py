import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

#validate verify bgp and add assert condition for vti lable addition

pytestmark = [
    pytest.mark.systemtest_07_tun_in_tun_verify_nat_auto_redistribute_in_vti,
    pytest.mark.tunnel_in_tunnel,
    pytest.mark.skip()
]
class systemtest_07_tun_in_tun_verify_nat_auto_redistribute_in_vti(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    ###### this testcase is disabled due to setup is not supported
     Tunnel in Tunnel setup
     Description:create configure ipsec tunnel between edge VR's and add vti configuration to verify tunnel in tunnel basic functionality.
     Supported Version: <redacted-ip>+
     Category/group:security
     Feature:tunnel in tunnel
     author: shankar

     steps:
         1. update vti config with NAT option enabled
         2. update vti config with auto redistribute disable
         3. verify discovered ip is natted ip
         4. verify routes of vti is not exchanged in remote ecvb1
         5. Configure vti interface and label with auto redistribute enable
         6. verify routes are exchanged
         7. Send ping between tga1 and tgb1 abd verify flow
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
        self.tunnel_name = ["To_vyosVR7_IPSEC","TEST_VR8"]
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.ecva_vti=[self.drive_data["ecva_vti_ip"][0]]
        self.ecvb_vti=[self.drive_data["ecvb_vti_ip"][0]]
        self.traffic_type = "ping"
        self.ecvb_vti="vti10"
        self.vti_label_name = "VTI_LABEL_IPV4"
        self.default_vrf = "Default"


    def test_07_tun_in_tun_verify_nat_auto_redistribute_in_vti(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.vti_data={"SQA-AUTO14-ECVA1":{"vti10":[self.ecva_vti[0],("0.0.0.0"),self.vti_lable,self.tunnel_name[0]]},
                        "SQA-AUTO14-ECVB1":{"vti10":[self.ecvb_vti[0],("0.0.0.0"),self.vti_lable,self.tunnel_name[2]]}
                        }
        self.ecva_underlay_tun_name = f"to_SQA-AUTO14-ECVB1_{self.vti_label_name}-{self.vti_label_name}"
        self.step.genStep("update vti information with NAT enabled and auto redistribute enabled")
        vti_out=self.get_vti_config(self.ecvb_vti, self.sps[1])
        vti_out["auto_distribute"]=False
        vti_out["behindNAT"]=True
        self.update_vti_config(self.ecvb_vti, vti_out, self.sps[1])
        self.step.genStep("verify vti ip in source and destination of underlay tunnel")
        data=self.get_underlay_tunnel_data(self.ecva_underlay_tun_name,self.sps[0])
        assert_equal(data["source"],self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][0])
        assert_not_equal(data["destination"],self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][0])
        self.step.genStep("verify vti ip is not auto distributed in ecvb end")
        subnets=self.spsessions[1].execute("show subnet learned")
        assert_true(self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][0] not in subnets)
        self.step.genStep("send icmp traffic and verify flow between ecva1 and ecvb1 TG's")
        expected_tunnel=f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.tb_para["TGB1-ETH1"]],sps=self.sps[0])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"],expected_tunnel)
        self.step.genStep('verify Rx Action in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["Rx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Rx Action"], expected_tunnel)
        self.step.genStep('verify WAN routing in flow: expected: %s, actual: %s' % (expected_tunnel, flow_details[0]['General']["Route"]["WAN routing"]))
        assert_equal(flow_details[0]['General']["Route"]["WAN routing"], expected_tunnel)
        vti_out=self.get_vti_config(self.ecvb_vti, self.sps[1])
        vti_out["auto_distribute"]=True
        vti_out["behindNAT"]="none"
        self.update_vti_config(self.ecvb_vti, vti_out, self.sps[1])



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




