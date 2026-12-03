import lab_credentials
import pytest
from conftest import assert_equal
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

pytestmark = [
    pytest.mark.systemtest_04_tun_in_tun_verify_alias_ip_in_vti,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_04_tun_in_tun_verify_alias_ip_in_vti(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Tunnel in Tunnel vti alias
    Description:update vti configuration with alias lable and alias ip with auto redistribute enable , verify tunnel established alias ip
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1. update vti config with alias ip and label with auto redistribute enable using cli command
        2. verify discovered ip in underlay tunnel is alias ip
        3. verify icmp traffic between tga1 and tgb1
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
        self.tunnel_name = ["To_vyosVR7_IPSEC", "IPsec_to_VR7", "TEST_VR8"]
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.ecva_vti=[self.drive_data["ecva_vti_ip"][0]]
        self.ecvb_vti=[self.drive_data["ecvb_vti_ip"][0]]
        self.traffic_type = "ping"
        self.ecvb_vti="vti10"
        self.vti_label_name = self.drive_data["all_wan_labels"][0]
        self.default_vrf = "Default"
        self.ecvb_underlay_tun_name = f"to_SQA-AUTO14-ECVA1_{self.vti_label_name}-{self.vti_label_name}"
        self.alias_ip=(lab_credentials.get('ip_1226'))
    def test_04_tun_in_tun_verify_alias_ip_in_vti(self):
        self.vti_data={"SQA-AUTO14-ECVA1":{"vti10":[self.ecva_vti[0],self.alias_ip,self.vti_lable,self.tunnel_name[0]]},
                        "SQA-AUTO14-ECVB1":{"vti10":[self.ecvb_vti[0],("0.0.0.0"),self.vti_lable,self.tunnel_name[2]]}
                        }
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep("update vti information with alias enabled and auto redistribute enabled")
        alias=self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][1]
        label=self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][2]
        cmd=f"interface vti10 virtual vti alias ipaddress {alias} netmask 255.255.255.252 label {label} behindNAT none autodistribute true"
        self.spsessions[0].execute(cmd)
        time.sleep(90)
        vti_out=getGmsRestSession(GmsRestURL.APPLIANCE_GET_VTI % self.nepks[0])
        #vti_out = self.get_vti_config(self.ecvb_vti, self.sps[0])
        logger.info(vti_out)
        assert_equal(vti_out["vti10"]["ipaddr_alias"],alias)
        for i in range(5):
            self.step.genStep("verify alias ip in destination and discovered ip of underlay tunnel")
            data = applianceGetBySp(RestURL.TUNNEL_ALIASES_ID % self.ecvb_underlay_tun_name, self.sps[1])
            tun_id = data[0]["id"]
            output=applianceGetBySp(RestURL.TUNNELS_CONFIG_AND_STATE,self.sps[1])
            logger.info(output)
            logger.info(output[tun_id]["state_bin"]["ipsec_nat_addr"])
            if output[tun_id]["state_bin"]["ipsec_nat_addr"] == self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][1]:
                break
            else:
                time.sleep(20)
                continue
        self.step.genStep('verify destination ip: expected: %s, actual: %s' % (self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][0],output[tun_id]["destination"]))
        assert_equal(output[tun_id]["destination"],self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][0])
        self.step.genStep('verify discovered ip: expected: %s, actual: %s' % (self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][1],output[tun_id]["state_bin"]["ipsec_nat_addr"]))
        assert_equal(output[tun_id]["state_bin"]["ipsec_nat_addr"], self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][1])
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


    def tearDown(self):
        try:
            vti_data={}
            logger.info("logged into teardown")
            vti_out = self.get_vti_config(self.ecvb_vti, self.sps[0])
            vti_out["auto_distribute"] = True
            vti_out["behindNAT"] = "none"
            vti_out["ipaddr_alias"]= ("0.0.0.0")
            vti_out["label_alias"] = ""
            vti_out["nmask_alias"] = 0
            vti_data["vti10"] = vti_out
            logger.info(vti_data)
            #self.update_vti_config(self.ecvb_vti, vti_data, self.sps[0])
            appliancePostBySp(RestURL.VTI, vti_data, self.sps[0])
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
            self.step.genStep("Reset flows in appliances")
            for sp in self.spsessions:
                sp.execute("active-flows reset-all")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




