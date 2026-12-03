import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_best_internet_breakout,
    pytest.mark.test_13_ipv6_segmentation_best_internet_breakout_2_v6_backup_and_2_v4_primary_balanced_brownout
]
class Test_13_ipv6_segmentation_best_internet_breakout_2_v6_backup_and_2_v4_primary_balanced_brownout(SystemVxoaIPv6SegmentationTemp,TestCase,):
    """
    VXOA-:Breakout on v4/v6 interface with sub-interface.
    Description: Add an IPv4 label to IPv4 wan0 interface and IPv6 label to wan0 sub-interface.
     Use these labels in breakout policies. Send the traffic and verify that
     IPv4 traffic goes through IPv4 passthrough tunnel and IPv6 traffic goes through IPv6 passthrough tunnel
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Add an IPv4 label to IPv4 wan0 interface and IPv6 label to wan0 sub-interface.
        2.Use these labels in breakout policies.
        3.fnd out the best internet link using tunbug command.
        4.verify break out is on best internet link.
        5. introduce delay and verify the traffic takes other link.

    """

    def setUp(self):
        self.init()
        self.step.genInfo("take a backup of the deployment profile")
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)
        self.interfaces = ["wan1"]
        self.internet_ips = self.drive_data['internet_ips']
        self.flow_ips = [self.tb_params["TGA1-ETH1-V6"], self.internet_ips[0]]
        self.flow_ips_1 = [self.tb_params["TGA1-ETH1"], self.internet_ips[1]]
        self.label = "INET1"
        self.label1 = "INET2"
        self.wan_ifname = 'wan1'
        self.sub_interfaces = [
            {"phy_interface": self.wan_ifname,
             "vrf": "Default",
             "label": self.label1,
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        self.label2 = "INET3"
        self.label3 = "INET4"
        self.wan_ifname2 = 'wan2'
        self.sub_interfaces2 = [
            {"phy_interface": self.wan_ifname2,
             "vrf": "Default",
             "label": self.label3,
             "fwmode": "",
             "zone": "Default",
             "vlan": 0}]
        self.wanemsessions = [createWanemCliSession(3)]
        self.interface_label = {"wan1": self.label, "wan1:1": self.label1,"wan2": self.label2, "wan2:1": self.label3}


    def test_13_ipv6_segmentation_best_internet_breakout_2_v6_backup_and_2_v4_primary_balanced_brownout(self):
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,fwmode_update=True, fwmodes=['StatefulSNAT'],
                                           interfaces=[self.wan_ifname], label_update=True, labels=[self.label])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces,fwmode_update=True, fwmodes=['StatefulSNAT'],
                                           interfaces=[self.wan_ifname], label_update=True, labels=[self.label1])

        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, fwmode_update=True,
                                           fwmodes=['StatefulSNAT'],
                                           interfaces=[self.wan_ifname2], label_update=True, labels=[self.label2])
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces2, fwmode_update=True,
                                           fwmodes=['StatefulSNAT'],
                                           interfaces=[self.wan_ifname2], label_update=True, labels=[self.label3])

        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, fwmode_update=True,
                                           fwmodes=['StatefulSNAT'],
                                           interfaces=[self.wan_ifname], label_update=True, labels=[self.label])
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces, fwmode_update=True,
                                           fwmodes=['StatefulSNAT'],
                                           interfaces=[self.wan_ifname], label_update=True, labels=[self.label1])

        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, fwmode_update=True,
                                           fwmodes=['StatefulSNAT'],
                                           interfaces=[self.wan_ifname2], label_update=True, labels=[self.label2])
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, sub_int_update=True,
                                           sub_interfaces=self.sub_interfaces2, fwmode_update=True,
                                           fwmodes=['StatefulSNAT'],
                                           interfaces=[self.wan_ifname2], label_update=True, labels=[self.label3])

        time.sleep(60)
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["8","2","9","6"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',


                          'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": [self.label_dict["INET4"],self.label_dict["INET2"]] , "backup": [self.label_dict["INET3"],self.label_dict["INET1"]] },
                                             "pathLoad": 2,
                                             "brownoutLossThreshold": 5,
                                             "brownoutLatencyThreshold": 50,
                                             "brownoutJitterThreshold": 0,
                                             },
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(120)
        self.check_ipsla_state()
        interfacesv4 = self.get_iface_ids(self.spsessions[0],ip="ipv4")
        interfacesv6 = self.get_iface_ids(self.spsessions[0],ip="ipv6")
        #ping the wan3 and wan3:1 ip address
        self.sendallIPv6Traffic(src_ip=self.flow_ips[0], internet_ip=self.flow_ips[1], src=self.tgs[0], dst_type='internet')
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_%s_Catchall' % self.interface_label[interfacesv6[0]]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_%s_Catchall' % self.interface_label[interfacesv6[0]]
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

        self.sendallTraffic(src_ip=self.flow_ips_1[0], internet_ip=self.flow_ips_1[1], src=self.tgs[0], dst_type='internet')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_%s_Catchall' % self.interface_label[interfacesv4[0]]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_%s_Catchall' % self.interface_label[interfacesv4[0]]
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

        self.step.genStep("Add loss in wan2 10% using tc qdisc commands , wait for 3-4 mins.")
        self.wanemsessions[0].execute("tc qdisc add dev eth2 root netem delay 100ms")
        config_result = self.wanemsessions[0].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth2 root refcnt 2 limit 1000 delay 100ms" in config_result)
        self.step.genInfo("Wait 3 mins.")
        self.abortTraffic(only_source=True)
        self.abortv6Traffic(only_source=True)
        self.resetFlows()
        time.sleep(190)
        assert_true(self.wan_ifname in self.get_iface_ids(self.spsessions[0], ip="ipv4")[0])
        assert_true(self.wan_ifname in self.get_iface_ids(self.spsessions[0], ip="ipv6")[0])

        self.sendallIPv6Traffic(src_ip=self.flow_ips[0], internet_ip=self.flow_ips[1], src=self.tgs[0],
                                dst_type='internet')
        self.sendallTraffic(src_ip=self.flow_ips_1[0], internet_ip=self.flow_ips_1[1], src=self.tgs[0],
                            dst_type='internet')
        time.sleep(10)
        #send traffic and verify
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_INET1_Catchall'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_INET1_Catchall'
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_INET2_Catchall'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_INET2_Catchall'
             }
        ]

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_ips_1[0], dst_ip=self.flow_ips_1[1], port="0", sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))


    def remove_latency_loss(self):
        self.step.genStep("Remove loss/letancy in wan2 10%/100ms  using tc qdisc commands.")
        self.wanemsessions[0].execute("tc qdisc del dev eth2 root netem delay 100ms")
        config_result = self.wanemsessions[0].execute("tc qdisc show")
        self.step.genInfo(config_result)
        assert_true("dev eth2 root refcnt 2 limit 10240p" in config_result)
        self.step.genInfo("Wait 2 mins.")
        time.sleep(120)


    def tearDown(self):
        try:
            self.restore_deployment()
            appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[1])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_latency_loss()
            self.removeBIO()
            self.abortTraffic(only_source=True)
            self.abortv6Traffic(only_source=True)

    def get_iface_ids(self, spsession, ip="ipv4"):
        """
        :param ids:(str) ids of interfaces
            Eg: "2 4 6"
        :param tunbug_res:(str) tunbug not1 command result
        :return:(list)interface names



        """
        tunbug_res = spsession.execute("tunbug not1")
        if ip == "ipv4":
            ids = re.findall(r'Primary list\(after brownout.*\): (.*) \r', tunbug_res)[0]
        else:
            ids = re.findall(r'IPv6 Backup list\(after brownout.*\): (.*) \r', tunbug_res)[0]
        for i in range(7):
            # dict([(id,iface1), (id,iface2)])
            if ip == "ipv4":
                ids_ifaces = dict(re.findall("(\d+)\s+/(\w+:1)", tunbug_res))
            else:
                ids_ifaces = dict(re.findall("(\d+)\s+/(\w+)", tunbug_res))
            try:
                interfaces = [ids_ifaces[key] for key in ids.split()]
                break
            except KeyError as missed_id:
                self.step.genInfo("id not found so running tunbug agaian, Exception: key error: " + str(missed_id))
                time.sleep(60)
                tunbug_res = spsession.execute("tunbug not1")
        self.step.genInfo("Result of ids and interface: " + str(interfaces))
        return interfaces





