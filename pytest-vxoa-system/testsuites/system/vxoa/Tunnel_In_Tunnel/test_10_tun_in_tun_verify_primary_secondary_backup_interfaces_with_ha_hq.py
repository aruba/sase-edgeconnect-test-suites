import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

pytestmark = [
    pytest.mark.systemtest_10_tun_in_tun_verify_primary_secondary_backup_interfaces_with_ha_hq,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_10_tun_in_tun_verify_primary_secondary_backup_interfaces_with_ha_hq(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Verify primary, secondary , backup interface labels with cross connect and bonding policy HA and HQ
    Description:create overlay cross connect tunnels between ecva1 and ecvb1 with HA and HQ policy and verify primary and secondary links by swapping the labels.
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1.verify primary and backup links with HA bonding policy is applied with tunnel in tunnel configuration
        2. create cross connect and update overlay config with bonding policy HQ and label swapping in primary and secondary
        3.verify tunnel in tunnel with icmp traffic between tga1 and tgb1
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1","SQA-AUTO14-ECVB1"]
        self.vr_names = ["SQA-AUTO14-VR1"]
        self.overlay_name = "Tunnel_In_Tunnel"
        self.tunnel_name = ["To_vyosVR7_IPSEC","TEST_VR8"]
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.traffic_type = "icmp"
        self.ecvb_vti="vti10"
        self.vti_label_name = self.drive_data["all_wan_labels"][0]
        self.default_vrf = "Default"
        self.ecva_underlay_tun_name = f"to_SQA-AUTO14-ECVB1_{self.vti_label_name}-{self.vti_label_name}"
        self.mtu="2000"
        self.wan0_dep_label = self.drive_data["all_wan_labels"][2]
        self.ecva_wan_underlay_tun_name=f"to_SQA-AUTO14-ECVB1_{self.wan0_dep_label}-{self.vti_label_name}"


    def test_10_tun_in_tun_verify_primary_secondary_backup_interfaces_with_ha_hq(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep("verify primary vti and backup mpls tunnel in ecva")
        name=f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        tun_out=self.spsessions[0].execute("show tunnel %s"%name)
        logger.info(tun_out)
        matched_lines = [line for line in tun_out.split('\n') if self.ecva_underlay_tun_name in line]
        self.step.genStep('verify (*)($) in : %s' % (matched_lines[0].strip()))
        assert_true("(*)($)" in matched_lines[0].strip())
        self.step.genStep("update overlay with cross connect,HQ,secondary lable as vti and boost enabled")
        self.update_overlay()
        time.sleep(60)
        self.overlay_id = self.gmsrest.get_overlay_id(self.overlay_name)
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=self.overlay_id)
        time.sleep(70)
        self.step.genStep("verify mpls and vti crossconnect tunnels with 4 count and primary interface to_SQA-AUTO14-ECVB1_VTI_LABEL_IPV4-MPLS1")
        name=f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        for i in range(3):
            tun_out=self.spsessions[0].execute("show tunnel %s"%name)
            logger.info(tun_out)
            self.step.genStep("verify four tunnels are created as cross connect is applied with two labels")
            matched_lines = [line.strip() for line in tun_out.split('\n') if "(*)" in line]
            if len(matched_lines)==4:
                break
            else:
                time.sleep(30)
                continue
        self.step.genStep('verify number of tunnel created is 4')
        assert_equal(len(matched_lines),4)
        prim=[tun for tun in matched_lines if "($$)" in tun]
        self.step.genStep('verify primary and secondary link: %s' % (self.drive_data["all_wan_labels"][2]))
        assert_true(self.drive_data["all_wan_labels"][0] in prim[0])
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

    def update_overlay(self):
        match={"overlayAcl": "{\"data\":{\"Overlay_Tunnel_In_Tunnel\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}
        overlay_data = {"name": self.overlay_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": match,
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan0_label,self.vti_lable], "backup": [],"multiCrossConnect": {"Group1": [self.wan0_label,self.vti_lable]}},
                        "bondingPolicy": "2",
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": True, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}
                        }
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(overlay_data)

    def tearDown(self):
        try:
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")
            self.step.genStep("Reset flows in appliances")
            for sp in self.spsessions:
                sp.execute("active-flows reset-all")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
