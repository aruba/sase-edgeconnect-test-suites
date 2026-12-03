import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

pytestmark = [
    pytest.mark.systemtest_02_tun_in_tun_verify_non_default_zone,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_02_tun_in_tun_verify_non_default_zone(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Tunnel in Tunnel verification with non-default zone in lan a wan
    Description: add non-default zone in lan and wan and verify tunnel in tunnel functions wihtout any issue
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1. create non-default zone in gms
        2. update non-default zone in lan and wan side of deployment zone
        3. update firewall zone security policies
        4. update vti config with non-default zone
        5. Send ping between tga1 and tgb1 abd verify flow and underlay vti tunnel info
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
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.ecvb_vti = "vti10"
        self.traffic_type = "ping"
        self.zones=["Alarm"]
        self.default_zone = "0"
        self.overlay_name = "Tunnel_In_Tunnel"
        self.__addZones(self.zones)
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        # logger.info(zones_rest)
        self.zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.zones[0]})])
        self.seca=f"{self.default_zone}_{self.zoneid}"
        self.secb=f"{self.zoneid}_{self.default_zone}"

    def test_02_tun_in_tun_verify_non_default_zone(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep("configure non default zone in ecva1 lan interface ")
        self._add_Lan_WAN_Zone(self.zoneid,self.default_zone)
        self._addSecurityPolicies()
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
        self.step.genStep('verify non default zone in security :expected: %s, actual: %s' % (self.zones[0], flow_details[0]['General']["Security"]["Flow Source Zone"]))
        assert_true(self.zones[0] in flow_details[0]['General']["Security"]["Flow Source Zone"])
        if len(self.tgs) > 0:
            for tgs in self.tgs:
                tgs["tgsess"].execute("killall ping")
                tgs["tgsess"].execute("killall iperf")
        self._add_Lan_WAN_Zone(self.zoneid, self.zoneid)
        vti_out = self.get_vti_config(self.ecvb_vti, self.sps[0])
        vti_out["zone"] = self.zoneid
        self.update_vti_config(self.ecvb_vti, vti_out, self.sps[0])
        time.sleep(10)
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
        self.step.genStep('verify non default zone in security :expected: %s, actual: %s' % (
        self.zones[0], flow_details[0]['General']["Security"]["Flow Source Zone"]))
        assert_true(self.zones[0] in flow_details[0]['General']["Security"]["Flow Source Zone"])


    def __addZones(self, zones):
        out=getGmsRestSession(GmsRestURL.ZONES_NEXTID)
        next_id=out["nextId"]
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i+next_id)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)


    def _add_Lan_WAN_Zone(self,lan,wan):
        for sp in self.sps:
            self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            #logger.info(self.output)
            if self.output["modeIfs"][0]["ifName"]=="lan0" and self.output["modeIfs"][1]["ifName"]=="wan0":
               self.output["modeIfs"][0]["applianceIPs"][0]["zone"]=lan
               self.output["modeIfs"][1]["applianceIPs"][0]["zone"]=wan
               self.output = appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
               #logger.info(self.output)

            else:
                return False

    def _addSecurityPolicies(self):
        self.data = {"data":
                         {"map1":
                              {self.seca:
                                   {"prio":
                                        {"10": {"match": {"acl": ""},
                                                "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                "gms_marked": False, "set": {"action": "allow"}},
                                         "65535": {"match": {"acl": ""},
                                                   "misc": {"rule": "enable", "logging": "disable"}, "comment": "",
                                                   "gms_marked": False, "set": {"action": "deny"}}}},
                               self.secb:
                                   {"prio":
                                        {"10": {"match": {"acl": ""},
                                                "misc": {"rule": "enable", "logging": "disable"},
                                                "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                                         "65535": {"match": {"acl": ""},
                                                   "misc": {"rule": "enable", "logging": "disable"},
                                                   "comment": "",
                                                   "gms_marked": False, "set": {"action": "deny"}}}}}},
                     "options": {"merge": False, "templateApply": False}}
        for sp in self.sps:
            self.output = appliancePostBySp(tail_url=RestURL.SECURITY_MAPS, data=self.data, sp=sp)

    def _deleteSecurityPolicies(self):
        policy = [self.seca,self.secb]
        for i in policy:
            for sp in self.sps:
                applianceRestDeleteBySp(tail_url=RestURL.SECURITY_MAPS + "/map1/" + i, sp=sp)


    def tearDown(self):
        try:
            #self.tearDown_Case()
            self.step.genStep("Restore default zone in deployment page and vti page")
            self._add_Lan_WAN_Zone(self.default_zone, self.default_zone)
            vti_out = self.get_vti_config(self.ecvb_vti, self.sps[0])
            vti_out["zone"] = self.default_zone
            self.update_vti_config(self.ecvb_vti, vti_out, self.sps[0])
            self._deleteSecurityPolicies()
            self.step.genStep("delete zone")
            zones_dict = {}
            postGmsRestSession(GmsRestURL.ZONES, zones_dict)
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)