import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

from api.common.cli_dependency import *
from api.common.gms_dependency import *
from testsuites.system.common.Flowlib import *

pytestmark = [
    pytest.mark.systest_vxoa_overlay_nondefault,
    pytest.mark.nondefault_route_ipv4_common,
    pytest.mark.test_ipv4_nonDefaultDisable_region_hairpin,
    pytest.mark.skip()
]

class test_ipv4_nonDefaultDisable_region_hairpin(SystemVxoaNonDefaultRouteTemp, TestCase):
    """
    GMS-13646:Test hair pin(non-default route feature disabled, mesh topology, NOT match internal subnet table, IPV4)
    author: zdai
    """
    def init(self):
        self.overlay_name = "OTest7"
        self.bonding_policy = 1
        self.sp2Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tgb1).group() + ".0/24"
        self.sp1Lan0_with_zero = re.search(r'\d+.\d+.\d+', self.tga1).group() + ".0/24"
        self.step.genInfo("self.sp2Lan0_with_zero:%s" % self.sp2Lan0_with_zero)
        self.wanem2_IP1 = re.search(r'\d+.\d+.\d+', self.sp1_wan1).group() + ".254" #self.tb_params['wanem2-eth1']

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")

        self.tgs_info = createSpecificTgInfos(['ospfreg-tga1', 'ospfreg-tga2', 'ospfreg-tgb1', 'ospfreg-tgb2'],params_match_rule='full')
        self.tga = self.tgs_info[0]  # Traffic Client A
        self.tga2 = self.tgs_info[1]
        self.tgb = self.tgs_info[2]  # Traffic Server B
        self.tgb2 = self.tgs_info[3]

        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps_name = ['ECVA', 'ECVB', 'ECVC']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.wanemsessions = [createWanemCliSession(), createWanemCliSession(1)]
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']

        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']

        self.sp3_lan0 = self.tb_params['ecvc-lan0-ip']
        self.sp3_lan1 = self.tb_params['ecvc-lan1-ip']
        self.sp3_wan0 = self.tb_params['ecvc-wan0-ip']
        self.sp3_wan1 = self.tb_params['ecvc-wan1-ip']

        #self.sp4_lan0 = self.tb_params['ecvd-lan0-ip']
        #self.sp4_wan0 = self.tb_params['ecvd-wan0-ip']
        #self.sp4_wan1 = self.tb_params['ecvd-wan1-ip']

        self.tga1 = self.tb_params['ospfreg-tga1']
        self.tga2 = self.tb_params['ospfreg-tga2']
        self.tgb1 = self.tb_params['ospfreg-tgb1']
        self.tgb2 = self.tb_params['ospfreg-tgb2']

        self.vr1_g1 = self.tb_params['VR1-g1']
        self.vr1_g2 = self.tb_params['VR1-g2']
        self.vr2_g1 = self.tb_params['VR2-g1']
        self.vr2_g2 = self.tb_params['VR2-g2']
        self.vr3_g1 = self.tb_params['VR3-g1']
        self.vr3_g2 = self.tb_params['VR3-g2']
        self.vr3_g3 = self.tb_params['VR3-g3']
        self.vr4_g1 = self.tb_params['VR4-g1']
        self.vr4_g2 = self.tb_params['VR4-g2']
        self.vr4_g3 = self.tb_params['VR4-g3']
        self.vr5_g1 = self.tb_params['VR5-g1']
        self.vr5_g2 = self.tb_params['VR5-g2']
        self.vr6_g1 = self.tb_params['VR6-g1']
        self.vr6_g2 = self.tb_params['VR6-g2']
        self.vr7_g1 = self.tb_params['VR7-g1']
        self.vr7_g2 = self.tb_params['VR7-g2']
        self.vr8_g1 = self.tb_params['VR8-g1']
        self.vr8_g2 = self.tb_params['VR8-g2']
        self.vr9_g1 = self.tb_params['VR9-g1']
        self.vr9_g2 = self.tb_params['VR9-g2']
        self.vr13_g1 = self.tb_params['VR13-g1']
        self.vr13_g2 = self.tb_params['VR13-g2']

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        deleteTunnel(self.spsessions)
        self.connectGms()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.isBrownout = True
        self.port = "2481"
        self.acl_name = "AnyTraffic"
        self.overlayType = None
        self.multiCrossConnect = {}
        self.bonding_policy_map = {"1": "High availability",
                                   "2": "High quality",
                                   "3": "High throughput",
                                   "4": "High efficiency"}
        self.init()
        self.noIPSLAInOverlay()

        command = ["system auto-subnet add-local-wan enable",
                   "system auto-subnet add-local-lan enable"]
        list(map(lambda x: self.spsessions[0].execute(x), command))
        list(map(lambda x: self.spsessions[1].execute(x), command))
        list(map(lambda x: self.spsessions[2].execute(x), command))

    def systemVxoaNonDefaultRouteTemp(self):
        self.configLabelsOnSP()

        """
        self.step.genStep("Set Region1 to vxa,vxc; Region2 to vxb.")
        # Set all appliance region default
        region_tmp = {"1.NE": "0",
                      "0.NE": "0",
                      "2.NE": "0",
                      "3.NE": "0"}
        postGmsRestSession(GmsRestURL.REGIONS_APP, region_tmp)
        # Delete region
        region_curr = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        self.step.genInfo("Region:%s"%region_curr)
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
                region_tmp = {"1.NE": "%s" % info["regionId"],  # ecva
                              "2.NE": "%s" % info["regionId"],  # ecvc
                              }
                postGmsRestSession(GmsRestURL.REGIONS_APP, region_tmp)
            elif info["regionName"] == "Region2":
                region_tmp = {"0.NE": "%s" % info["regionId"],  # ecvb
                              }
                postGmsRestSession(GmsRestURL.REGIONS_APP, region_tmp)

        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv4": [
                "<redacted-ip>/16",
                "<redacted-ip>/16",

            ],
            "ipv6": [
                "<redacted-ip>/16"
            ],
            "nonDefaultRoutes": "false"
        }

        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        assert_false(out1['nonDefaultRoutes'])

        self.step.genStep("Config ACL on appliances...")
        self.deleteAllACLPolicies()
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Add a ACL %s and ACL policy on SP%s" % (self.acl_name, i))
            sess.execute('access-list %s 10 permit matchstr any' % self.acl_name)

        self.step.genStep("Config overlay...")
        data = {
            "name": self.overlay_name,
            #"id": 1,
            "topology": {
                "topologyType": 1,
                "hubs": [
                    "0.NE",  # ecvb
                    "2.NE"  # ecvc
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
                             filter(lambda x: x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvb', 'ospfreg-ecvc'],
                                    appliances))
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)
        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2)  # a to c
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=2)  # b to c
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=4)  # c to a, c to b
        """

        self.step.genStep(" DISABLE NON DEFAULT ROUTE FEATURE. ")
        subnet_data = {
            "ipv4": [
                (lab_credentials.get('ip_2899') + "/16"),
                (lab_credentials.get('ip_3021') + "/16"),

            ],
            "ipv6": [
                (lab_credentials.get('ip6_0836') + "/16")
            ],
            "nonDefaultRoutes": "false"
        }

        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        out1 = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        assert_false(out1['nonDefaultRoutes'])

        self.step.genStep("Config ACL on appliances...")
        self.deleteAllACLPolicies()
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Add a ACL %s and ACL policy on SP%s" % (self.acl_name, i))
            sess.execute('access-list %s 10 permit matchstr any' % self.acl_name)

        self.step.genStep("Config overlay between evca to ecvc...")
        data = {
            "name": "hairp_a2c",  # self.overlay_name,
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
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvc']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)

        self.step.genStep("Config overlay between evcb to ecvc...")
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
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecvb', 'ospfreg-ecvc']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id1)

        self.step.genStep("Wait for 15 secs.")
        time.sleep(15)
        self.step.genStep("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2)  # a to c
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=2)  # b to c
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=4)  # c to a, c to b

        self.step.genStep((("Clean 0.0.0.0 on appliance...")))
        for num, sess in enumerate(self.spsessions):
            sess.execute((('no subnet 0.0.0.0/0')))
        self.step.genStep("Add tg subnet to appliances...")
        spa_cmd = ["subnet %s metric 49" % self.sp1Lan0_with_zero,
                   "subnet %s advertize enable" % self.sp1Lan0_with_zero,
                   "subnet %s advertize-bgp disable" % self.sp1Lan0_with_zero,
                   "subnet %s advertize-ospf disable" % self.sp1Lan0_with_zero]
        list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))
        spb_cmd = ["subnet %s metric 49" % self.sp2Lan0_with_zero,
                    "subnet %s advertize enable" % self.sp2Lan0_with_zero,
                    "subnet %s advertize-bgp disable" % self.sp2Lan0_with_zero,
                    "subnet %s advertize-ospf disable" % self.sp2Lan0_with_zero]
        list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

        self.step.genStep("Add default route on ecvc...")
        spc_cmd = [
                (("subnet 0.0.0.0/0 metric 49")),
                (("subnet 0.0.0.0/0 advertize enable")),
                (("subnet 0.0.0.0/0 advertize-bgp disable")),
                (("subnet 0.0.0.0/0 advertize-ospf disable"))
                ]
        list(map(lambda x: self.spsessions[2].execute(x), spc_cmd))
        # Wait for more than 60 seconds
        time.sleep(61)
        self.sendPingTraffic()
        self.getFlowFromSP(spsession=self.sps[2], internetFlowExp='Yes', subnetExp=self.sp2Lan0_with_zero,
                           SDWANExp='External', wanroutingExp=self.overlay_name, lanroutingExp='HAIRPIN')

    def test_ipv4_nonDefaultDisable_region_hairpin(self):
        self.systemVxoaNonDefaultRouteTemp()

    def getFlowFromSP(self, spsession=None, subnetExp='', wanroutingExp='', lanroutingExp='',SDWANExp='',internetFlowExp=''):
        #spsession = self.sps[2]
        self.flowthings = Flowlib()
        #max1, seq1 = self.flowthings.latest_FlowID_rest(self.tga1, self.tgb1)
        #detailInfo1 = self.flowthings.latestFlow_details(max1, seq1)

        max1, seq1 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1, self.tgb1), spsession, spsession["mgmt_addr"])
        detailInfo1 = self.flowthings.flow_details_by_SP(max1, seq1, spsession, spsession["mgmt_addr"])

        if (internetFlowExp != ''):
            InternetFlowInfo = detailInfo1["General"]["Route"]["Internet flow"]
            self.step.genInfo('Internet flow: %s' % detailInfo1["General"]["Route"]["Internet flow"])
            assert_true(internetFlowExp in InternetFlowInfo)
        if (SDWANExp != ''):
            SDWANInfo = detailInfo1["Internet"]["Internet"]["SDWAN Fabric"]
            self.step.genInfo('Internet-Internet-SDWAN Fabric: %s' % detailInfo1["Internet"]["Internet"]["SDWAN Fabric"])
            assert_true(SDWANExp in SDWANInfo)
        if(subnetExp!=''):
            subnetInfo = detailInfo1["General"]["Route"]["Subnet"]
            self.step.genInfo('General-Route-Subnet: %s' % detailInfo1["General"]["Route"]["Subnet"])
            assert_true(subnetExp in subnetInfo)
        if(wanroutingExp!=''):
            wanrouting = detailInfo1["General"]["Route"]["WAN routing"]
            self.step.genInfo('General-Route-WAN routing: %s' % wanrouting)
            assert_true(wanroutingExp in wanrouting)
        if (lanroutingExp != ''):
            lanrouting = detailInfo1["General"]["Route"]["LAN routing"]
            self.step.genInfo('General-Route-LAN routing: %s' % lanrouting)
            assert_true(lanroutingExp in lanrouting)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            subnet_data = {
                "ipv4": [
                    (lab_credentials.get('ip_2899') + "/16"),
                    (lab_credentials.get('ip_3021') + "/16"),

                ],
                "ipv6": [
                    (lab_credentials.get('ip6_0836') + "/16")
                ],
                "nonDefaultRoutes": "false"
            }
            res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)

            spa_cmd = ["system auto-subnet add-local-wan enable", "system auto-subnet add-local-lan enable",
                       "no subnet %s" % self.sp1Lan0_with_zero]
            list(map(lambda x: self.spsessions[0].execute(x), spa_cmd))

            spb_cmd = ["system auto-subnet add-local-wan enable", "system auto-subnet add-local-lan enable",
                       "no subnet %s" % self.sp2Lan0_with_zero]
            list(map(lambda x: self.spsessions[1].execute(x), spb_cmd))

            spc_cmd = ["system auto-subnet add-local-wan enable", "system auto-subnet add-local-lan enable",
                       (("no subnet 0.0.0.0/0"))]
            list(map(lambda x: self.spsessions[2].execute(x), spc_cmd))
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.deleteAllACLPolicies()

            """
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
                else:
                    pass
            """
            self.abortSendTrafficsByPing()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)