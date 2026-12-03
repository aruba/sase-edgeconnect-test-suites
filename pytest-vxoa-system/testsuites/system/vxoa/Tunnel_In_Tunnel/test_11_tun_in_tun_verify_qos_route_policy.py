import pytest
from templates.vxoa.system_vxoa_tunnel_in_tunnel_temp import *

pytestmark = [
    pytest.mark.systemtest_11_tun_in_tun_qos_route_policy,
    pytest.mark.tunnel_in_tunnel
]
class systemtest_11_tun_in_tun_qos_route_policy(SystemVxoaTunnelInTunnelTemp, TestCase):
    """
    Verify icmp traffic with qos and route policy
    Description:create qos and route policy and verify icmp traffic between ecva1 and ecvb1 takes tunnel in tunnel path
    Supported Version: <redacted-ip>+
    Category/group:security
    Feature:tunnel in tunnel
    author: shankar

    steps:
        1.config qos policy in ecva1
        2.configure route policy in ecva1
        3.verify ICMP traffic between tga1 and tgb1 and priority in map in flow details
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGB1"]
        self.sp_names = ["SQA-AUTO14-ECVA1"]
        self.vr_names = ["SQA-AUTO14-VR1"]
        self.overlay_name = "Tunnel_In_Tunnel"
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.src_ip=self.tb_para["TGA1-ETH1"]
        self.dest_ip=self.tb_para["TGB1-ETH1"]
        self.traffic_type = "ping"
        self.expected_tunnel = f"to_SQA-AUTO14-ECVB1_{self.overlay_name}"
        self.port = self.drive_data['port']
        self.pri = self.drive_data['priority']
        self.tc = self.drive_data['tc']
        self.dscp = self.drive_data['dscp']

    def test_11_tun_in_tun_qos_route_policy(self):
        self.tg_client=self.tgs[0]
        self.tg_server=self.tgs[1]
        self.step.genStep("add route policy ")
        self.add_route_policy()
        self.step.genStep("add qos policy ")
        self.default_qos = applianceGetBySp(RestURL.QOS_MAPS, self.sps[0])
        # Add Rule with priority 10, set action as traffic class 2 - interactive, the rest default.
        # Add another Rule with priority 20, source and destination subnets, set action as traffic class 1 - default, LAN DSCP af11, WAN DSCP af12.
        self.step.genStep('Go to QoS Policies page and clear the table.')
        deleteQoSPolicies(self.spsessions[0])
        self.step.genStep('Add rule with Priority "%s", Traffic Class "%s", the rest default.' % (self.pri[0], self.tc[0]))
        self.spsessions[0].execute("qos-map map1 %s match protocol ip any any" % self.pri[0])
        self.spsessions[0].execute("qos-map map1 %s set traffic-class %s" % (self.pri[0], self.tc[0]))
        self.step.genStep('Add another rule with Priority "%s", Traffic Class "%s", LAN QoS "%s", WAN QoS "%s".' % (
            self.pri[1], self.tc[0], self.dscp[0], self.dscp[1]))
        self.spsessions[0].execute("qos-map map1 %s match protocol ip any any" % self.pri[1])
        self.spsessions[0].execute(
            "qos-map map1 %s set traffic-class %s lan-qos %s wan-qos %s" % (self.pri[1], self.tc[0], self.dscp[0], self.dscp[1]))
        # Go to Webui, Monitoring -> Current Flows (detailed).
        # Find the QoS policy priority, verify it is priority 10, and traffic class is 3.
        time.sleep(60)
        self.step.genStep("send icmp traffic and verify flow between ecva1 and ecvb1 TG's")
        self.sendTraffic(self.tb_para["TGB1-ETH1"])
        time.sleep(10)
        flow_details = self.getFlowDetailRestByIPs(val="0", ips=[self.tb_para["TGA1-ETH1"], self.tb_para["TGB1-ETH1"]],sps=self.sps[0])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["Tx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Tx Action"],self.expected_tunnel)
        self.step.genStep('verify Rx Action in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["Rx Action"]))
        assert_equal(flow_details[0]['General']["Route"]["Rx Action"], self.expected_tunnel)
        self.step.genStep('verify WAN routing in flow: expected: %s, actual: %s' % (self.expected_tunnel, flow_details[0]['General']["Route"]["WAN routing"]))
        assert_equal(flow_details[0]['General']["Route"]["WAN routing"], self.expected_tunnel)
        self.step.genStep('verify route priority in map in flow: expected: %s, actual: %s' % ("120", flow_details[0]['General']["Route"]["Priority in Map"]))
        assert_equal(flow_details[0]['General']["Route"]["Priority in Map"], "120")
        self.step.genStep('verify qos priority in map in flow: expected: %s, actual: %s' % (self.pri[0], flow_details[0]['General']["QoS"]["Priority in Map"]))
        assert_equal(flow_details[0]['General']['QoS']['Priority in Map'], self.pri[0])
        self.step.genStep('verify qos priority in map in flow: expected: %s, actual: %s' % (self.tc[0], flow_details[0]['General']["QoS"]["Traffic Class Configured"]))
        assert_equal(flow_details[0]['General']['QoS']['Traffic Class Configured'], self.tc[0])


    def add_route_policy(self):
        route_policies = applianceGetBySp(RestURL.ROUTE_MAPS, self.sps[0])
        route_policies['data']['map1']['prio']['120'] = {'comment': '', 'self': 120, 'set': {'0': {'tun_pri': self.expected_tunnel, 'drop_ena': False, 'self': 0, 'auto_mod': 'default', 'auto_ena': False, 'passthru_shape_ena': True, 'down_action': 'drop', 'auto_overlay': 0, 'passthru_ena': False, 'peer': '', 'auto_prefif': 'none'}}, 'gms_marked': False,
                                                              'match': {'0': {'src_ip': self.tb_para["TGA1-ETH1"]+'/24', 'dst_ip': self.tb_para["TGB1-ETH1"]+'/24', 'self': 0, 'application': 'Icmp', 'acl': ''}}}
        appliancePostBySp(RestURL.ROUTE_MAPS, route_policies, self.sps[0])

    def delete_route_policy(self):
        self.step.genStep("Delete route policies.")
        data_to_post = {
            "map1":{
                "120":""
        }
        }
        appliancePostBySp(RestURL.ROUTE_MAP_DELETE, data_to_post, self.sps[0])


    def tearDown(self):
        try:
            #self.tearDown_Case()
            self.delete_route_policy()
            self.step.genStep('Delete all QoS policies.')
            deleteQoSPolicies(self.spsessions[0])
            self.output = appliancePostBySp(tail_url=RestURL.QOS_MAPS, data=self.default_qos, sp=self.sps[0])
            time.sleep(10)
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)