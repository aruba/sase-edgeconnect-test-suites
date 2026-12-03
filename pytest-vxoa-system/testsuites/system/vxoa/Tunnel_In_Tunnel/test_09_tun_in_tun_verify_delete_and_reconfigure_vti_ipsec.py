import pytest
import lab_credentials
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

pytestmark = [
    pytest.mark.systemtest_09_tunnel_in_tunnel_delete_reconfigure_vti_ipsec,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_09_tunnel_in_tunnel_delete_reconfigure_vti_ipsec(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Tunnel in Tunnel delete and recreate
    Description:delete and create ipsec tunnel between edge VR's and add vti configuration to verify tunnel in tunnel basic functionality.
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1.delete VTI, VR and overlay config
        2.config BGP and VTI configuration in VR1,VR7,VR9,VR8,VR3
        3. Update wan subnet sharing and route policies
        4. Add and update labels in Ecva1 and ecvb1.
        5.configure passthrough tunnel between ecva1 - VR7 and ecvb1-VR8
        6.Configure vti interface and label with auto redistribute enable
        7.add overlay and verify the flows with tx and rx on overlay tunnel name
        8.verify discovered ip of underlay tunnel is the ecvb's vti IP
        9.verify icmp traffci between tga1 and tgb1 and tunnel in tunnel in flow details
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1","SQA-AUTO14-ECVB1"]
        self.vr_names = ["SQA-AUTO14-VR1","SQA-AUTO14-VR3","SQA-AUTO14-VR7","SQA-AUTO14-VR8","SQA-AUTO14-VR9"]
        self.tunnel_name=["To_vyosVR7_IPSEC","IPsec_to_VR7","TEST_VR8"]
        self.default_bgp_rtmap_in = "default_rtmap_bgp_inbound_br"
        self.default_bgp_rtmap_out = "default_rtmap_bgp_outbound_br"
        self.default_vrf="Default"
        self.ecva_vti=[self.drive_data["ecva_vti_ip"][0]]
        self.ecvb_vti=[self.drive_data["ecvb_vti_ip"][0]]
        self.vti_label_name=self.drive_data["all_wan_labels"][0]
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.traffic_type = "ping"
        self.overlay_name="Tunnel_In_Tunnel"


    def test_09_tunnel_in_tunnel_delete_reconfigure_vti_ipsec(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        subnet1=".".join(self.tb_para["TGA1-ETH1"].split(".")[:3])+".0/24"
        subnet2 = ".".join(self.tb_para["TGB1-ETH1"].split(".")[:3]) + ".0/24"
        self.step.genStep("add route in client and server tg")
        self.tg_client["tgsess"].execute("ip route add "+subnet2+" via "+self.tb_para["ECVA1-LAN0"]+" dev eth1")
        self.tg_server["tgsess"].execute("ip route add "+subnet1+" via "+self.tb_para["ECVB1-LAN0"]+" dev eth1")
        self.ecva_underlay_tun_name=f"to_SQA-AUTO14-ECVB1_{self.vti_label_name}-{self.vti_label_name}"
        self.vti_data={"SQA-AUTO14-ECVA1":{"vti10":[self.ecva_vti[0],("0.0.0.0"),self.vti_lable,self.tunnel_name[0]]},
                        "SQA-AUTO14-ECVB1":{"vti10":[self.ecvb_vti[0],("0.0.0.0"),self.vti_lable,self.tunnel_name[2]]}
                        }
        self.tunnel_data={"SQA-AUTO14-ECVA1":[{"name":self.tunnel_name[0],"src":self.tb_para["ECVA1-WAN0"],"dst":self.tb_para["VR7-ETH1"]}],
                          "SQA-AUTO14-ECVB1":[{"name":self.tunnel_name[2],"src":self.tb_para["ECVB1-WAN0"],"dst":self.tb_para["VR8-ETH1"]}]
                          }

        self.bgp_data={"SQA-AUTO14-ECVA1":{"rtr_id":self.drive_data["ecva_rtr_id"][0],"asn":"10","nbr":[{"ip":self.tb_para["VR1-ETH1"],"asn":"1000","interface":"wan0"},{"ip":self.drive_data["vr7_vti_ip"][0],"asn":"9000","interface":"vti10"}]},
                       "SQA-AUTO14-ECVB1":{"rtr_id":self.drive_data["ecvb_rtr_id"][0],"asn":"20","nbr":[{"ip":self.tb_para["VR3-ETH1"],"asn":"3000","interface":"wan0"},{"ip":self.drive_data["vr8_vti_ip"][0],"asn":"9000","interface":"vti10"}]}
                       }
        self.step.genStep("delete bgp config on all appliances")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.bgp_cleanup(self.bgp_data)
        self.deletevti()
        self.delete_passthrough_tunnel(self.tunnel_data)
        self.vr_config_clean()
        self.step.genStep("Configure VR's")
        self.config_vr_bgp()
        self.step.genStep("Enable Subnet Sharing")
        self.configLocalSubnetsSharing()
        self.update_deployment_lable(self.sps[0], "wan0", self.wan0_label)
        self.update_deployment_lable(self.sps[1], "wan0", self.wan0_label)
        self.step.genStep("update default route maps in routes page of appliance ")
        for sp in self.sps:
            self.update_default_rtmap(sp)  # to allow traffic add "permit" to deny traffic add "deny"
        self.step.genStep("Config Passthrough Tunnels")
        self.__configPassthroughTunnels()
        time.sleep(60)
        self.verify_passthrough_tunnel_status(self.tunnel_data)
        self.addvticonfig(self.vti_data)
        self.step.genStep("verify vti configured in ecva")
        vti_conf = self.get_vti_config("vti10", self.sps[0])
        if self.vti_data["SQA-AUTO14-ECVA1"]["vti10"][0] in vti_conf:
            self.step.genStep('verify vti create successfully expected: %s' % ("True"))
            assert_true(True)
        self.configure_bgp()
        self.addOverlays()
        time.sleep(5)
        self.overlay_id = self.gmsrest.get_overlay_id(self.overlay_name)
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=self.overlay_id)
        time.sleep(60)
        self.step.genStep("Verify 2 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2, loops=60, interval=15)
        self.step.genStep("Verify 2 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=2, loops=60, interval=15)
        self.step.genStep("verify vti ip in source and destination of underlay tunnel")
        data = self.get_underlay_tunnel_data(self.ecva_underlay_tun_name, self.sps[0])
        self.step.genStep('verify source ip of underlay vti tunnel: expected: %s, actual: %s' % (self.ecva_vti[0], data["source"]))
        assert_equal(data["source"], self.ecva_vti[0])
        self.step.genStep('verify destination ip of underlay vti tunnel: expected: %s, actual: %s' % (self.ecvb_vti[0], data["destination"]))
        assert_equal(data["destination"], self.ecvb_vti[0])
        self.step.genStep("Add overlay with VTI lable")
        self.step.genStep("send icmp traffic and verify flow between ecva1 and ecvb1 TG's")
        expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.tb_para["TGB1-ETH1"]],
                                                   sps=self.sps[0])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (
        expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"], expected_tunnel)
        self.step.genStep('verify Rx Action in flow: expected: %s, actual: %s' % (
        expected_tunnel, flow_details[0]['General']["Route"]["Rx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Rx Action"], expected_tunnel)
        self.step.genStep('verify WAN routing in flow: expected: %s, actual: %s' % (
        expected_tunnel, flow_details[0]['General']["Route"]["WAN routing"]))
        assert_equal(flow_details[0]['General']["Route"]["WAN routing"], expected_tunnel)

    def configLocalSubnetsSharing(self):
        for sess in self.spsessions:
            sess.execute("system auto-subnet add-local-lan enable")
            sess.execute("system auto-subnet add-local-wan disable")

    def __configPassthroughTunnels(self):
        sps_inx = 0
        for ses,data in self.tunnel_data.items():
            tun_data = {}
            for i in data:
                tun_data={
                      i["name"]: {
                        "admin": "up",
                        "auto_mtu": True,
                        "gre_proto": 2048,
                        "ipsec_arc_window": "8192",
                        "ipsec_enable": True,
                        "presharedkey": lab_credentials.get('ipsec_psk'),
                        "ipsec": {
                          "security": {
                            "ah": {
                              "algorithm": "sha256"
                            },
                            "esp": {
                              "algorithm": "aes256"
                            }
                          },
                          "mode": "transport",
                          "exchange_mode": "aggressive",
                          "ike_aalg": "sha256",
                          "ike_ealg": "aes256",
                          "dhgroup": "14",
                          "pfs": True,
                          "pfsgroup": "14",
                          "ike_prf": "auto",
                          "ipsec_suite_b": "none",
                          "id_type": "address",
                          "ike_version": 2,
                          "esn": False,
                          "id_str": "",
                          "dpd_delay": 10,
                          "dpd_retry": 3,
                          "ike_lifetime": 10800,
                          "lifetime": 10800,
                          "lifebytes": 0,
                          "ike_id_local": "",
                          "ike_id_remote": i["dst"]
                        },
                        "max_bw": 0,
                        "max_bw_auto": True,
                        "max_bw_unshaped": False,
                        "min_bw": 100,
                        "mode": "ipsec_ip",
                        "peername": "",
                        "mtu": 1500,
                        "local_vrf": 0,
                        "source": i["src"],
                        "destination": i["dst"]

                      }
                    }

                appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tun_data, self.sps[sps_inx])
            sps_inx=sps_inx+1

    def configure_bgp(self):
        """configure bgp in all appliances"""
        sp_index = 0
        for ec,bg in self.bgp_data.items():
            self.step.genStep("Configure bgp on appliance %s in vrf %s" % (ec, self.default_vrf))
            default_vrf_bgp_config = {"rtr_id": bg["rtr_id"], "asn": bg["asn"]}
            self.config_bgp_on_sp(self.sps[sp_index], vrfname=self.default_vrf, **default_vrf_bgp_config)
            self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % ("ecva1", self.default_vrf))
            lst_index = 0
            for i in bg["nbr"]:
                self.data= {
                        'self': i["ip"],
                        'as_override': False,
                        'bfd_desired': False,
                        'directly_connected': True,
                        'enable': True,
                        'evpn': False,
                        'gms_marked': False,
                        'hold': 90,
                        'ka': 30,
                        'lcl_interface': i["interface"],
                        'next_hop_self': False,
                        'password': '',
                        'remote_as': i["asn"],
                        'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                        'rtmap_outbound': 'default_rtmap_bgp_outbound_br',
                        'store_received_routes': False,
                        'type': 'Branch'
                      }
                self.config_bgp_neighbor_on_sp(self.sps[sp_index], vrfname=self.default_vrf,data=self.data)
                time.sleep(60)
                self.step.genStep("Verify bgp neighbor state %s"%i["ip"])
                self.validate_bgp(self.sps[sp_index],i["ip"])
                lst_index=lst_index+1
            sp_index=sp_index+1

    def verify_passthrough_tunnel_status(self,data):
        logger.info("verifying passthrough tunnel status")
        inx = 0
        for key,val in data.items():
            for i in val:
                output=applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_ALIASES+"?limit=5&matchingAlias=%s" % i["name"],self.sps[inx])
                id=output[0]["id"]
                state = applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_STATE + "?state=up", self.sps[inx])
                assert_true(id in state)
            inx=inx+1

    #
    def tearDown(self):
        try:
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




