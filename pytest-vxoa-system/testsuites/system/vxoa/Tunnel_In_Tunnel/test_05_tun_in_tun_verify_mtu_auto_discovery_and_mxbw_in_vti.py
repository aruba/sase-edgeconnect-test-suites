import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

pytestmark = [
    pytest.mark.systemtest_05_tun_in_tun_verify_mtu_auto_discovery_and_mxbw_in_vti,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_05_tun_in_tun_verify_mtu_auto_discovery_and_mxbw_in_vti(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
     Tunnel in Tunnel mtu auto discovery and max bandwidth of vti tunnel is 90 percentage of actual
     Description:iupdate mtu value higher than default value ie 2000 in all the interfaces across the path and verify it is auto discovered .
     Supported Version: <redacted-ip>+
     Category/group:security
     Feature:tunnel in tunnel
     author: shankar

     steps:
         1. configure higher mtu 2000 in all the interfaces ecva1,ecvb1,vr1,vr7,vr9,vr8,vr3
         2. reconfigure overlay
         3. verify newly added mtu is updated in the underlay tunnel of vti
         4. revert default mtu value in all devices
         5.verify max bandwidth value of vti tunnel is 90% of actual tunnel
     """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1","SQA-AUTO14-ECVB1"]
        self.vr_names = ["SQA-AUTO14-VR1","SQA-AUTO14-VR3","SQA-AUTO14-VR7","SQA-AUTO14-VR8","SQA-AUTO14-VR9"]
        self.overlay_name = "Tunnel_In_Tunnel"
        self.tunnel_name = ["To_vyosVR7_IPSEC","TEST_VR8"]
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.traffic_type = "tcp"
        self.ecvb_vti="vti10"
        self.vti_label_name =self.drive_data["all_wan_labels"][0]
        self.wan0_dep_label=self.drive_data["all_wan_labels"][2]
        self.default_vrf = "Default"
        self.ecva_underlay_tun_name = f"to_SQA-AUTO14-ECVB1_{self.wan0_dep_label}-{self.wan0_dep_label}"
        self.mtu="2000"
        self.ecva_wan_underlay_tun_name=f"to_SQA-AUTO14-ECVB1_{self.vti_label_name}-{self.vti_label_name}"


    def test_05_tun_in_tun_verify_mtu_auto_discovery_and_mxbw_in_vti(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep("update interface mtu to %s on all EC and VR in the tunnel path" % self.mtu)
        self.spsessions[0].execute("interface wan0 mtu %s" % self.mtu)
        self.spsessions[1].execute("interface wan0 mtu %s" % self.mtu)
        for vr in self.vrs:
            vr["vr_sess"].execute("config\n")
            self.step.genStep("adding configuration in %s\n" %vr["name"])
            vr["vr_sess"].execute("config")
            vr["vr_sess"].execute("set interfaces ethernet eth1 mtu %s\n" % self.mtu)
            vr["vr_sess"].execute("set interfaces ethernet eth2 mtu %s\n" % self.mtu)
            vr["vr_sess"].execute("set interfaces ethernet eth4 mtu %s\n" % self.mtu)
            vr["vr_sess"].execute("commit\n")
            time.sleep(4)
            vr["vr_sess"].execute("save\n")
            vr["vr_sess"].execute("exit\n")
        intrfc=self.spsessions[1].execute("show interface wan0")
        self.step.genStep('verify configured mtu in wan0 interface, actual: %s' % self.mtu)
        assert_true(self.mtu in intrfc)
        self.step.genStep("remove and apply overlay to check mtu auto discovery")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        time.sleep(5)
        self.addOverlays()
        time.sleep(5)
        overlay_id = self.gmsrest.get_overlay_id(self.overlay_name)
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=overlay_id)
        time.sleep(80)
        self.step.genStep("verify mpls underlay tunnel mtu data auto discovered to %s" % self.mtu)
        data=applianceGetBySp(RestURL.TUNNEL_ALIASES_ID % self.ecva_underlay_tun_name,self.sps[0])
        tun_id=data[0]["id"]
        output=applianceGetBySp(RestURL.TUNNELS_CONFIG_AND_STATE,self.sps[0])
        self.step.genStep("verify mtu %s with actual 1500" % self.mtu)
        assert_equal(output[tun_id]["mtu"],self.mtu)
        max_bw=output[tun_id]["cur_max_bw"]
        self.step.genStep("verify current max bw of vti tunnel is 90% of wan interface max bw")
        data1=applianceGetBySp(RestURL.TUNNEL_ALIASES_ID % self.ecva_wan_underlay_tun_name,self.sps[0])
        id1=data1[0]["id"]
        result=int(output[id1]["cur_max_bw"])/int(max_bw) #3600 / 4000  # result is 0.5
        percent = f'{result:.0%}'  # prints "90%"
        logger.info(percent)
        self.step.genStep('verify 90 percentage bandwidth of actual tunnel: expected: %s, actual: %s' % ("90%",percent))
        assert_equal(percent,"90%")
        self.step.genStep("send tcp traffic and verify flow between ecva1 and ecvb1 TG's")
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
            self.spsessions[0].execute("interface wan0 mtu 1500" )
            self.spsessions[1].execute("interface wan0 mtu 1500")
            for vr in self.vrs:
                self.step.genStep("adding configuration in %s" % vr["name"])
                vr["vr_sess"].execute("config")
                vr["vr_sess"].execute("set interfaces ethernet eth1 mtu 1500")
                vr["vr_sess"].execute("set interfaces ethernet eth2 mtu 1500")
                vr["vr_sess"].execute("set interfaces ethernet eth4 mtu 1500")
                vr["vr_sess"].execute("commit")
                time.sleep(2)
                vr["vr_sess"].execute("save")
                vr["vr_sess"].execute("exit")
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




