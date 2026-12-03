import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_verify_relay_hubandspoke_mode_server_from_spoke,
    pytest.mark.skip()
]
class TestVerifyLanDhcpRelayConfiguration(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_21:Verification of DHCP Relay feature with appliances configured in "hub and spoke" mode and the DHCP Server is reachable from Spoke
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tga_eth1, self.tgb_eth1, self.wm1_eth1]  # offshore8:self.wm1_eth1,self.tgb_eth1
        self.tgInterface = 1
        self.dhcprelayip = self.sp4lan0
        self.wanemnxthop = [self.sp4wan0, "eth2"]
        self.howmuch = 6  # not include default
        self.vlanbegin = int(re.split(r'\.', self.dhcprelayip)[1]) + 1  # 13
        self.overlay_name = "Overlay_test111"
        self.dhcpclient = self.tgs[3]
        self.acl_name = "AnyTraffic"

    def test_verify_relay_hubandspoke_mode_server_from_spoke(self):
        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[0]['tgsess'])
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.stopDHCPServer(self.tgs[3]['tgsess'])
        self.restoreDeployment()
        # configure mgmt route
        self.addMGMTRouteOnAppliance(spsession=self.spsessions[3])
        self.configLabelsOnSP()
        """
        self.step.genStep("Set Region1 to vxa,vxd; Region2 to vxb.")
        # Set all appliance region default
        region_tmp = {"1.NE": "0",
                      "0.NE": "0",
                      "2.NE": "0",
                      "3.NE": "0"}
        postGmsRestSession(GmsRestURL.REGIONS_APP, region_tmp)
        # Delete region
        region_curr = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        self.step.genInfo("Region:%s" % region_curr)
        for i, info in enumerate(region_curr):
            if info["regionName"] == "Region1" or info["regionName"] == "Region2":
                deleteGmsRestSession(GmsRestURL.REGION_DELETE % (int(info["regionId"])))
        # Config region
        set_region = [
            {"regionName": "Region1"},
            {"regionName": "Region2"}
        ]
        map(lambda x: postGmsRestSession(GmsRestURL.REGIONS_NAME, x), set_region)

        region_list = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        self.step.genInfo("Region:%s" % region_list)
        for i, info in enumerate(region_list):
            if info["regionName"] == "Region1":
                region_tmp = {
                            "0.NE": "%s" % info["regionId"],  # ecva
                            "3.NE": "%s" % info["regionId"],  # ecvd
                            }
                postGmsRestSession(GmsRestURL.REGIONS_APP, region_tmp)
            elif info["regionName"] == "Region2":
                region_tmp = {"1.NE": "%s" % info["regionId"],  # ecvb
                              }
                postGmsRestSession(GmsRestURL.REGIONS_APP, region_tmp)
        #Config overlay
        self.step.genStep("Config overlay...")
        data = {
            "name": self.overlay_name,
            # "id": 1,
            "topology": {
                "topologyType": 1,
                "hubs": [
                    "1.NE",  # ecvb
                    "3.NE"  # ecvd
                ],
                "useRegions": True
            },
            "match": {
                "overlayAcl": "{\"data\":{\"Overlay_test111\":{\"entry\":{\"10\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
            },
            "brownoutThresholds": {
                "loss": 0,
                "latency": 0,
                "jitter": 0
            },
            "wanPorts": {
                "primary": [
                    "1"
                ],
                "backup": [],
                "multiCrossConnect": {}
            },
            "bondingPolicy": 1,
            "useBackupOnBrownout": False,
            "trafficClass": "1",
            "tunnelUsagePolicy": {
                "1": {
                    "condition": 1,
                    "links": [
                        "1-1"
                    ]
                },
                "2": {
                    "condition": 2,
                    "links": [
                        "1-1"
                    ]
                }
            },
            "boostTraffic": False,
            "overlayFallbackOption": "3",
            "lanDscp": "trust-lan",
            "wanDscp": "be",
            "internetPolicy": {
                "policyList": [
                    "backhaul_via_overlay",
                    "local_breakout"
                ],
                "localBreakout": {
                    "primary": [
                        "1"
                    ],
                    "backup": []
                }
            },
            "hubInternetPolicies": {},
            "zoneId": 0
        }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=4))
        nepks_selected = map(lambda x: x['nePk'],
                             filter(lambda x: x['hostName'] in ['OFFSHORE6-VXA', 'OFFSHORE6-VXB', 'OFFSHORE6-VXD'],
                                    appliances))
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2)  # a to d
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=2)  # b to d
        self.verifyTunnelsUpCount([self.spsessions[3]], max_tun=4)  # d to a, d to b
        """

        self.step.genStep("Config ACL on appliances...")
        self.deleteAllACLPolicies()
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Add a ACL %s and ACL policy on SP%s" % (self.acl_name, i))
            sess.execute('access-list %s 10 permit matchstr any' % self.acl_name)

        self.step.genStep("Config overlay between evca to ecvb...")
        data = {
            "name": "hairp_a2b",  # self.overlay_name,
            "topology": {
                "topologyType": 1,
            },
            "match": {"acl": self.acl_name},
            "brownoutThresholds": {
                "loss": 0,
                "latency": 0,
                "jitter": 0
            },
            "wanPorts": {
                "primary": [
                    "1"
                ],
                "backup": [],
                "multiCrossConnect": {}
            },
            "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
            "bondingPolicy": 1,
            "useBackupOnBrownout": False,
            "trafficClass": "1",
            "tunnelUsagePolicy": {
                "1": {
                    "condition": 1,
                    "links": [
                        "1-1"
                    ]
                },
                "2": {
                    "condition": 2,
                    "links": [
                        "1-1"
                    ]
                }
            },
            "boostTraffic": False,
            "overlayFallbackOption": "3",
            "lanDscp": "trust-lan",
            "wanDscp": "be",
            "internetPolicy": {
                "policyList": [
                    "backhaul_via_overlay",
                    "local_breakout"
                ],
                "localBreakout": {
                    "primary": [
                        "1"
                    ],
                    "backup": []
                }
            },
            "hubInternetPolicies": {},
            "zoneId": 0
        }

        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=4))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['OFFSHORE6-VXA', 'OFFSHORE6-VXB']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)

        self.step.genStep("Config overlay between evca to ecvd...")
        data = {
            "name": self.overlay_name,
            "topology": {
                "topologyType": 1,
            },
            "match": {"acl": self.acl_name},
            "brownoutThresholds": {
                "loss": 0,
                "latency": 0,
                "jitter": 0
            },
            "wanPorts": {
                "primary": [
                    "1"
                ],
                "backup": [],
                "multiCrossConnect": {}
            },
            "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
            "bondingPolicy": 1,
            "useBackupOnBrownout": False,
            "trafficClass": "1",
            "tunnelUsagePolicy": {
                "1": {
                    "condition": 1,
                    "links": [
                        "1-1"
                    ]
                },
                "2": {
                    "condition": 2,
                    "links": [
                        "1-1"
                    ]
                }
            },
            "boostTraffic": False,
            "overlayFallbackOption": "3",
            "lanDscp": "trust-lan",
            "wanDscp": "be",
            "internetPolicy": {
                "policyList": [
                    "backhaul_via_overlay",
                    "local_breakout"
                ],
                "localBreakout": {
                    "primary": [
                        "1"
                    ],
                    "backup": []
                }
            },
            "hubInternetPolicies": {},
            "zoneId": 0
        }

        self.ol_id1 = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id1)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=4))
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['OFFSHORE6-VXA', 'OFFSHORE6-VXD']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id1)

        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount([self.spsessions[3]], max_tun=2)  # d to a
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=2)  # b to a
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=4)  # a to b, a to d

        self.step.genStep("Clean 0.0.0.0 on appliance...")
        for num, sess in enumerate(self.spsessions):
            sess.execute('no subnet 0.0.0.0/0')

        self.step.genStep("Add default route on ecva...")
        spa_cmd = [
            "subnet 0.0.0.0/0 metric 49",
            "subnet 0.0.0.0/0 advertize enable",
            "subnet 0.0.0.0/0 advertize-bgp disable",
            "subnet 0.0.0.0/0 advertize-ospf disable"
        ]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        # Wait for more than 60 seconds
        time.sleep(61)

        self.dhcpclient['tgsess'].execute("ping %s &" % self.tga_eth1)
        self.verifyFlow1(self.tgd_eth1, self.tga_eth1, port1=0, port2=0, sp=self.sps[3], appExp="Icmp")
        self.dhcpclient['tgsess'].execute("killall ping")

        self.dhcpclient['tgsess'].execute("ping %s &" % self.tgb_eth1)
        self.verifyFlow1(self.tgd_eth1, self.tgb_eth1, port1=0, port2=0, sp=self.sps[3], appExp="Icmp")
        self.dhcpclient['tgsess'].execute("killall ping")

        self.step.genStep("Config relay and tg vlan...")
        i = 0
        vlanNetwork = self.vlanbegin
        self.subinterfaceNO = 0
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                            session=self.sps[3])
        while i < self.howmuch:
            # Config 50 VLAN on ECVD
            vlanrelayip = self.dhcprelayip.replace("%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                 re.split(r'\.', self.dhcprelayip)[1],
                                                                 re.split(r'\.', self.dhcprelayip)[2]),
                                                   "%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                 vlanNetwork,
                                                                 re.split(r'\.', self.dhcprelayip)[2]))
            command = ["system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (vlanrelayip, vlanNetwork)]
            list(map(lambda x: self.spsessions[3].execute(x), command))
            # Config 50 VLAN on tgd
            self.dhcpclient['tgsess'].execute("ifdown eth1")
            self.__enableDHCPInterface(tg=self.dhcpclient, interfaceNO=1, vlanId=vlanNetwork)
            # Config 50 DHCP Relay
            self.subinterfaceNO = i + 1
            # self.subinterfaceNO=0 is lan0, =1+ is vlan begin
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                                session=self.sps[3])
            i = i + 1
            vlanNetwork = vlanNetwork + 1
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[3])

        ave = int((self.howmuch + 1) / len(self.dhcpserver)) + 1
        vlan1 = self.vlanbegin - 1
        # Config vlan's server
        for i, server in enumerate(self.dhcpserver):
            vlan2 = vlan1 + (i * ave)
            wanemsession = ""
            if server == self.tgd_eth1:
                wanemsession = self.tgs[3]['tgsess']
            elif server == self.tgb_eth1:
                wanemsession = self.tgs[1]['tgsess']
            elif server == self.tga_eth1:
                wanemsession = self.tgs[0]['tgsess']
            elif server == self.wm1_eth1:
                wanemsession = self.wanemsession
            self.configDHCPserveronwanem2(configFromIp=self.dhcprelayip, configRouter=self.dhcprelayip,
                                          wanemsession=wanemsession, wanemnetw=self.dhcpserver[i],
                                          endIp=230, configvlan=True, vlanNetwork=vlan2, vlannum=ave)
        messResult = self.verifyDHCPpackage(session=self.spsessions[3], tg=self.dhcpclient, interfaceNO=self.tgInterface,
                                            sessioninterface="lan0")
        assert_true(self.discoverTag in messResult)
        assert_true(self.offerTag in messResult)

        # Verify all vlan get ip on tga
        ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get vlan ip from tga:%s" % ipresult)
        self.step.genStep("1.Verify IP address assignment is successful")
        # Verify eth1
        tgInterface = 1
        self.verifyAssignment(tgsession=self.dhcpclient, server=self.dhcpserver[0], dhcprelayip=self.dhcprelayip,
                              tgInterface=tgInterface)
        # Verify vlan
        for i, server in enumerate(self.dhcpserver):
            vlan2 = self.vlanbegin + (i * ave)
            serversession = self.dhcpserver[i]
            j = 0
            vlanNetwork = vlan2
            if j < ave:
                tgInterface = "1.%s" % vlanNetwork
                vlanrelayip = self.dhcprelayip.replace("10.%s.164" % re.split(r'\.', self.dhcprelayip)[1],
                                                       "10.%s.164" % vlanNetwork)
                self.verifyAssignment(tgsession=self.dhcpclient, server=serversession, dhcprelayip=vlanrelayip,
                                      tgInterface=tgInterface)
                j = j + 1
                vlanNetwork = vlanNetwork + 1
        self.step.genStep("2.Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0],
                         appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], ipresult[0], port1=67, port2=68, sp=self.sps[0],
                         appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], ipresult[0], port1=67, port2=68, sp=self.sps[1],
                         appExp='Bootp-dhcp')
        self.verifyFlow1(ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[3],
                         appExp='Bootp-dhcp')
        self.step.genStep("3.Initiate a release/renew from all the clients")
        # Verify that DHCP release/renew messages generated from the clients are relayed to the Servers by appliance and renewal is successful.
        # no release message sent to server
        self.step.genStep(
            "4.Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        # Since the BOOTP packets are flooded from the appliance, there should not be any memory leak or high CPU spike seen
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[3])

    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):
        self.enableDHCPInterface(tg, interfaceNO, vlanId)

    def restoreDeployment(self):
        self.restoreTgVlan()
        spc_cmd = ["system auto-subnet add-local-wan enable", "system auto-subnet add-local-lan enable"]
        list(map(lambda x: self.spsessions[3].execute(x), spc_cmd))

        spb_cmd = ["system auto-subnet add-local-wan enable", "system auto-subnet add-local-lan enable"]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        spa_cmd = ["system auto-subnet add-local-wan enable", "system auto-subnet add-local-lan enable",
                   "no subnet 0.0.0.0/0"]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.deleteAllACLPolicies()
