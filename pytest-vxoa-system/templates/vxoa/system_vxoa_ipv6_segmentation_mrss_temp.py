from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import os,re
import itertools
import lab_credentials

class SystemVxoaIpv6SegmentationMrssTemp(SystemVxoaVRFTemp):
    """
    Temp file to configure ipv6 segmentation with mrss feature, contains functions to add and verify below
    1. Configure deployment
    2. Configure overlay and apply
    3. Configure related routes, zones
    4. Send traffic and verify it is allowed
    5. Configure security policy to allow
    6. Reboot and verify the traffic is up after reboot
    7.Verify flows with vrf id and zone id using REST API

     author: shankar
    """

    # Overload the "init" method to initialize or change variable
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tg_names = ["SQA-AUTO23-TGA1", "SQA-AUTO23-TGA3", "SQA-AUTO23-TGB1", "SQA-AUTO23-TGC2",
                         "SQA-AUTO23-TGC3", "SQA-AUTO23-TGD1"]
        self.sp_names = ["SQA-AUTO23-ECVA", "SQA-AUTO23-ECVB", "SQA-AUTO23-ECVC", "SQA-AUTO23-ECVD"]
        self.vr_names = ["SQA-AUTO23-VR1"]
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.traffic_type == "ping"
        self.ip_type == 'ipv6'
        self.regions=["Region-A","Region-B"]

    # Overload the "after" method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        logger.info("setup started")
        self.init()
        self.vrf_init()
        self.tgs = createSpecificTgInfos(self.tg_names, "full")
        self.sps = []
        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        self.gmsrest = GmsRest()
        self.add_gms_interface_label()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.all_segments = self.drive_data['all_segments']
        self.all_zones = self.drive_data['all_zones']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.dep_vrfs = self.all_segments
        self.dep_zones = self.all_zones
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.wan0_label = self.wan_labels[self.drive_data["all_wan_labels"][0]]
        self.wan1_label = self.wan_labels[self.drive_data["all_wan_labels"][1]]
        self.wan0_sub_label = self.wan_labels[self.drive_data["all_wan_labels"][2]]
        self.wan1_sub_label = self.wan_labels[self.drive_data["all_wan_labels"][3]]
        self.lan0_label = self.lan_labels[self.drive_data["all_lan_labels"][0]]
        self.lan2_label = self.lan_labels[self.drive_data["all_lan_labels"][1]]
        self.wan0_ipv4_label = self.wan_labels[self.drive_data["all_wan_labels"][4]]
        self.wan1_ipv4_label = self.wan_labels[self.drive_data["all_wan_labels"][5]]
        self.acl_name = "overlayAcl"
        self.nepks = []
        for ne in self.sp_names:
            netpk = self.gmsrest.getAppliancesNepk(ne)
            self.nepks.append(netpk)
        self.apply_nepks = [self.nepks[0], self.nepks[1], self.nepks[2], self.nepks[3]]
        self.src_df_seg_ips = [self.tb_para['TGC2-ETH1-V6'], self.tb_para['TGC2-ETH1']]
        self.dst_df_seg_ips = [self.tb_para['TGA1-ETH1-V6'], self.tb_para['TGA1-ETH1']]
        self.src_blu_seg_ips = [self.tb_para['TGC3-ETH1-V6'], self.tb_para['TGC3-ETH1']]
        self.dst_blu_seg_ips = [self.tb_para['TGA3-ETH1-V6'], self.tb_para['TGA3-ETH1']]
        self.dst_red_seg_ips = [self.tb_para['TGD1-ETH1-V6'], self.tb_para['TGD1-ETH1']]
        self.google_ip = [(lab_credentials.get('ip6_0166')), (lab_credentials.get('ip_0385'))]
        self.tg_client = self.tgs[4]
        self.segment_ids=[]
        for seg in self.segments:
            self.segment_ids.append(str(self.get_segment_id(seg)))
        logging.info(self.segment_ids)

    def get_segment_id(self, segment="Default"):
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg["name"] == segment:
                return seg["id"]

    def configLocalSubnetsSharing(self):
        for sess in self.spsessions:
            sess.execute("system auto-subnet add-local-lan enable")
            sess.execute("system auto-subnet add-local-wan disable")

    def get_segments(self, detail=True):
        self.step.genInfo("Fetching existing segments ")
        segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        if detail is True:
            return list(segments.values())
        else:  # Return only segment ids
            return list(segments.keys())

    def get_zone_ids(self):
        self.step.genStep("Fetching All vrf zone id's")
        vrf_zone = getGmsRestSession(GmsRestURL.VRF_ZONES)
        ##self.step.genInfo(vrf_zone_map)
        return [i for i in vrf_zone]
        for key, value in vrf_zone.items():
            if value["name"] == zone:
                return key

    def get_vrf_seg_zone_id(self, seg, zone):
        segment_id = self.get_segment_id(seg)
        self.step.genStep("Fetching All vrf zone id's")
        vrf_seg_zone = getGmsRestSession(GmsRestURL.VRF_SEGMENT_ZONES_MAPS)
        ##self.step.genInfo(vrf_zone_map)
        for i in vrf_seg_zone:
            if i['vrfId'] == segment_id and i['zoneName'] == zone:
                return (i['zoneId'])

    def all_zone_combinations(self, data):
        keys = list(data.keys())
        results = {}
        for src, dst in itertools.product(keys, repeat=2):
            src_zones = [v['id'] for v in data[src].values()]
            dst_zones = [v['id'] for v in data[dst].values()]
            results[(src, dst)] = [list(pair) for pair in itertools.product(src_zones, dst_zones)]
        return results

    def addOverlays(self, BIOdetail=None, name=None, acl_type=None, fallback=None):
        self.step.genStep("Creating overlays")
        if fallback == None:
            fallback = "3"
        acl = "Overlay_" + name
        if acl_type == None:
            overlay_acl = "overlayAcl"
            value_acl = """{\"data\":{\"""" + acl + """\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"""
        else:
            overlay_acl = "acl"
            value_acl = acl_type
        if BIOdetail is None:
            BIOdetail = {"name": name, "topology": {"topologyType": 2, "hubs": [self.nepks[0], self.nepks[1],self.nepks[3]],
                                                    "useRegions": True, "externalHubs": []},
                         "match": {overlay_acl: value_acl},
                         "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                         "wanPorts": {"primary": [self.wan0_label, self.wan0_sub_label],
                                      "backup": [self.wan1_label], "multiCrossConnect": {}},
                         "bondingPolicy": 2, "useBackupOnBrownout": False, "trafficClass": "1",
                         "tunnelUsagePolicy": {}, "boostTraffic": False,
                         "overlayFallbackOption": fallback, "lanDscp": "trust-lan", "wanDscp": "be",
                         "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                            "localBreakout": {"primary": [self.wan1_label],
                                                              "backup": [self.wan1_sub_label]}},
                         "hubInternetPolicies": {
                             self.nepks[0]: {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": [self.wan1_label],
                                                               "backup": [self.wan1_sub_label]}},
                             self.nepks[1]: {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                             "localBreakout": {"primary": [self.wan1_label],
                                                               "backup": [self.wan1_sub_label]}
                                             }
                             }
                         }

        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        # logger.info(BIOdetail)
        postGmsRestSession(tail_url="gms/overlays/config", post_data=BIOdetail)
        ##self.step.genInfo("Overlays created")

    def get_overlay_id(self, overlay):
        # get overlay id
        self.step.genStep("Fetching Overlay id of overlay:" + overlay)
        self.ol_id = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG)
        id = ""
        for i in self.ol_id:
            ##self.step.genInfo(i)
            if i['name'] == overlay:
                id = i['id']
                return id
            else:
                continue
        if id == None:
            return False

    def config_hubs(self):
        self.step.genStep("configure ecva as hub")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[0],
                           post_data={"id": self.nepks[0], "networkRole": 1})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[1],
                           post_data={"id": self.nepks[1], "networkRole": 1})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[2],
                           post_data={"id": self.nepks[2], "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[3],
                           post_data={"id": self.nepks[3], "networkRole": 1})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[4],
                           post_data={"id": self.nepks[4], "networkRole": 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.nepks[5],
                           post_data={"id": self.nepks[5], "networkRole": 0})

    def config_HA(self):
        "Configure HA between ecva and ecvb lan1 interface"
        data = {
            "0": {
                "appliances": [
                    {
                        "nePk": self.nepks[0],
                        "haIf": "lan1",
                        "haSyncInfo": {
                            "haSyncInterface": "lan1.164",
                            "localIP": (lab_credentials.get('ip_2867')),
                            "peerIP": (lab_credentials.get('ip_2866')),
                            "vlanMask": 0
                        }
                    },
                    {
                        "nePk": self.nepks[1],
                        "haIf": "lan1",
                        "haSyncInfo": {
                            "haSyncInterface": "lan1.164",
                            "localIP": (lab_credentials.get('ip_2866')),
                            "peerIP": (lab_credentials.get('ip_2867')),
                            "vlanMask": 0
                        }
                    }
                ],
                "subnet": (lab_credentials.get('ip_2853') + "/24"),
                "mask": 30,
                "vlanStart": 100,
                "v6HaSubnet": (lab_credentials.get('ip6_0829') + "/112"),
                "v6HaMask": 126
            }
        }
        postGmsRestSession(GmsRestURL.HAGROUPS, data)

    def sendTraffic(self, tg_client=None, tg_server=None, dst_ip=None):
        if self.traffic_type == "ping" and self.ip_type == 'ipv6':
            self.step.genInfo("Start send ping traffic")
            tg_client["tgsess"].execute("killall ping6")
            time.sleep(2)
            tg_client["tgsess"].execute("nohup ping6 %s -c 10&" % dst_ip)
        elif self.ip_type == 'ipv4':
            self.step.genInfo("Start send ping traffic")
            tg_client["tgsess"].execute("killall ping")
            time.sleep(2)
            tg_client["tgsess"].execute("nohup ping %s -c 10&" % dst_ip)
        else:
            self.step.genInfo("Start send tcp traffic")
            self.tg_server["tgsess"].execute("killall iperf")
            tg_client["tgsess"].execute("killall iperf")
            time.sleep(2)
            tg_server["tgsess"].execute("nohup iperf -p 6000 -s &")
            tg_client["tgsess"].execute("nohup iperf -c %s -p 6000 -t 200 &" % dst_ip)

    def GetFlowWithVrfId1(self, netpk=None, src=None, dst=None, protocol=None, port=None, vrf1=None, vrf2=None,
                          dscp="any", zone1=None, zone2=None, port1=None, port2=None, uptime=None):
        # get specific flow details with sequence id and flow id
        self.step.genStep("Fetching Flow with src and dst ip")
        if uptime == None:
            uptime = "last5m"
        if vrf1 and port:
            # self.url="flow/"+netpk+"/q?ip1="+src+"&&&ip2="+dst+"&&port2="+port+"&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url = "flow?nePk=" + netpk + "&ip1=" + src + "&&&ip2=" + dst + "&&port2=" + port + "&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
                vrf1) + "&vrf2=" + str(
                vrf2) + "&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        elif vrf1 and zone1:
            # self.url=self.url="flow/"+netpk+"/q?ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&zone1="+str(zone1)+"&zone2="+str(zone2)+"&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url = "flow?nePk=" + netpk + "&ip1=" + src + "&&&ip2=" + dst + "&&&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
                vrf1) + "&vrf2=" + str(vrf2) + "&&&&protocol=" + protocol + "&&dscp=any&&&&zone1=" + str(
                zone1) + "&zone2=" + str(
                zone2) + "&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        elif vrf1:
            # self.url="flow/"+netpk+"/q?ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url = "flow?nePk=" + netpk + "&ip1=" + src + "&&&ip2=" + dst + "&&&ipEitherFlag=true&portEitherFlag=true&vrf1=" + str(
                vrf1) + "&vrf2=" + str(
                vrf2) + "&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        elif port1 and port2:
            # self.url = "flow/" + netpk + "/q?ip1=" + src + "&&port1="+port1+"&ip2=" + dst + "&&port2="+port2+"&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url = "flow?nePk=" + netpk + "&ip1=" + src + "&&port1=" + port1 + "&ip2=" + dst + "&&port2=" + port2 + "&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        else:
            # self.url="flow/"+netpk+"/q?ip1="+src+"&&&ip2="+dst+"&&&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol="+protocol+"&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime="+uptime+"&bytes=total&duration=any&"
            self.url = "flow?nePk=" + netpk + "&ip1=" + src + "&&&ip2=" + dst + "&&&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        self.step.genStep(self.url)
        self.af1 = getGmsRestSession(self.url)
        # self.step.genInfo(self.af1)
        fl_lst = [x for x in self.af1["flows"] if src and dst in x]
        ##self.step.genInfo(fl_lst)
        if len(fl_lst) >= 1:
            for i in fl_lst:
                if dst in i:
                    id = i[0]
                    seq = i[1]
                    break
                else:
                    return False
            # self.getflowurl = "flow/flowDetails2/" + netpk + "/q?id=" + str(id) + "&seq=" + str(seq)
            self.getflowurl = "flow/flowDetails2?nePk=" + netpk + "&id=" + str(id) + "&seq=" + str(seq)
            self.af2 = getGmsRestSession(self.getflowurl)
            ##self.step.genInfo(self.af2)
            return self.af2
        else:
            ##self.step.genInfo("Flow not found")
            return False

    def reboot(self, index=0):
        self.spsessions[index].execute("wr m")
        self.spsessions[index].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[index]])
        self.step.genStep("Wait 50 seconds to reboot spa")
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.spsessions[index].close()
        self.spsessions[index] = ApplianceSession(self.sps[index])

    def applyOverlays(self, num_tunnels=6):
        """
        Apply overlays to appliances
        """
        # self.restoreLabels()
        self.step.genStep("Apply overlay to appliances. %s" % self.apply_overlays)
        overlays = self.gmsrest.getOverlays()
        for ol, nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x["name"] == ol][0]["id"]
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i, ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x["hostName"].lower().endswith(ne)][0]["id"]
            self.gmsrest.addApplyOverlays(nepk=nepk, overlayid=id)
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=num_tunnels, loops=60, interval=15)

    def configureSecurityPolicies(self, secmaps={}, sps=None):
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, sps)
        time.sleep(120)

    def updateZoneForDeployment(self, sps=None, interface_name=[], zone_value=0):
        deployment = applianceGetBySp(RestURL.DEPLOYMENT, sps)

        for interface in deployment["modeIfs"]:
            if interface["ifName"] in interface_name:
                interface["applianceIPs"][0]["zone"] = zone_value

        ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, sps)
        self.step.genInfo("Post API return value: %s" % ret)

    def configureSec(self, sps=None, data_list=["1_0", "0_1"]):
        sec_data = {
            "data": {
                "map1": {
                }
            },
            "options": {
                "merge": False,
                "templateApply": False
            }
        }
        for item in data_list:
            sec_data["data"]["map1"][item] = {
                "prio": {
                    "10": {
                        "match": {
                            "acl": ""
                        },
                        "misc": {
                            "rule": "enable",
                            "logging": "disable",
                            "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                            "action": "allow"
                        }
                    },
                    "65535": {
                        "match": {
                            "acl": ""
                        },
                        "misc": {
                            "rule": "enable",
                            "logging": "disable",
                            "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                            "action": "deny"
                        }
                    }
                }
            }
        self.configureSecurityPolicies(secmaps=sec_data, sps=sps)

    def delete_security_map(self, sps):
        self.step.genStep("Deleting security map data as tearDown process")
        orig_smap = {
            "data": {
                "map1": {}
            },
            "options": {
                "merge": False,
                "templateApply": False
            }
        }
        appliancePostBySp(RestURL.SECURITY_MAPS, orig_smap, sps)

    def add_gms_interface_label(self):
        data = {
            "wan": {
                "1": {
                    "name": self.drive_data["all_wan_labels"][0],
                    "active": True,
                    "topology": 0
                },
                "2": {
                    "name": self.drive_data["all_wan_labels"][1],
                    "active": True,
                    "topology": 0
                },
                "3": {
                    "name": "LTE",
                    "active": True,
                    "topology": 2
                },
                "6": {
                    "name": self.drive_data["all_wan_labels"][2],
                    "active": True,
                    "topology": 0
                },
                "7": {
                    "name": self.drive_data["all_wan_labels"][3],
                    "active": True,
                    "topology": 0
                },
                "8": {
                    "name": self.drive_data["all_wan_labels"][4],
                    "active": True,
                    "topology": 0
                },
                "9": {
                    "name": self.drive_data["all_wan_labels"][5],
                    "active": True,
                    "topology": 0
                }
            },
            "lan": {
                "4": {
                    "name": "Voice",
                    "active": True,
                    "topology": 0
                },
                "5": {
                    "name": "Data",
                    "active": True,
                    "topology": 0
                }
            }
        }
        postGmsRestSession(tail_url=GmsRestURL.GMS_INTERFACELABELS, post_data=data)
        time.sleep(30)

    def update_ipsla_vrrp_monitor(self, sps):
        data = applianceGetBySp(RestURL.IPSLA_CONFIG_MANAGERS, sps)
        ipsladata = {
            "operation": {
                "OPR_vrrp-monitor_1137": {
                    "type": "vrrp-monitor",
                    "port-name": "lan1"
                }
            },
            "upAction": "def-subnet",
            "downAction": {
                "DN_ACTION_subnet-metric_1137": {
                    "type": "subnet-metric",
                    "delta": "10"
                }
            },
            "enable": True,
            "comment": "",
            "interval": "30",
            "routeLabelId": 0,
            "gms_marked": False
        }
        data["MGR_vrrp-monitor_1137"] = ipsladata
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, data, sps)

    def delete_ipsla_vrrp_monitor(self, sps):
        ipsla_data = applianceGetBySp(RestURL.IPSLA_CONFIG_MANAGERS, sps)
        if "MGR_vrrp-monitor_1137" in ipsla_data:
            ipsla_data.pop("MGR_vrrp-monitor_1137")
            logger.info(ipsla_data)
            appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsla_data, sps)
        else:
            logger.info("MGR_vrrp-monitor_1137 rule not found")
        # applianceRestDeleteBySp(RestURL.IPSLA_CONFIG_MANAGERS+"/MGR_vrrp-monitor_1137",sps)

    def update_ipsla_with_ipv6_dns(self):
        self.post_data = {
            "enableIpslaRuleOrchestration": True,
            "type": "ip-monitor",
            "destination": (lab_credentials.get('ip_3020') + ",") + lab_credentials.get('ipsla_host') + ("," + lab_credentials.get('ip6_0222') + "," + lab_credentials.get('ip6_0223')),
            "keepAliveInterval": 1,
            "upThreshold": 3,
            "downThreshold": 30,
            "interval": 30,
            "samplingWindow": 300,
            "upLoss": "0",
            "downLoss": "0",
            "upLatency": "0",
            "downLatency": "0",
            "metricCombination": "metric-or",
            "routeLabelId": "1"
        }
        self.step.genStep('update default ipsla rule with ipv6 address')
        postGmsRestSession(GmsRestURL.GMS_IPSLA, self.post_data)

    """
    Template for updating multiple interfaces in deployment at once for MRSS scenario.
    """
    def update_deployment(self, sps, interfaces=None, segments=None, zones=None, labels=None, sub_labels=None):
        """
        Update multiple interfaces in deployment, each with its own segment, zone, label, and sub_label.
        Args:
            sps: Appliance object
            interfaces: list of interface names
            segments: list of segment names (same order as interfaces)
            zones: list of zone names (same order as interfaces)
            labels: list of labels (same order as interfaces)
            sub_labels: list of sub_labels (same order as interfaces)
        """
        self.output = applianceGetBySp(RestURL.DEPLOYMENT, sps)
        if interfaces is None:
            interfaces = []
        if segments is None:
            segments = ["Default"] * len(interfaces)
        if zones is None:
            zones = ["Default"] * len(interfaces)
        if labels is None:
            labels = [""] * len(interfaces)
        if sub_labels is None:
            sub_labels = [""] * len(interfaces)
        for rtr, i in enumerate(self.output["modeIfs"]):
            if i['ifName'] in interfaces:
                idx = interfaces.index(i['ifName'])
                seg_id = self.get_segment_id(segment=segments[idx])
                zone_id = self.get_vrf_seg_zone_id(segments[idx], zones[idx])
                if labels[idx] is not None:
                    i["applianceIPs"][0]["label"] = labels[idx]
                i["applianceIPs"][0]["zone"] = zone_id
                i["applianceIPs"][0]["vrf"] = seg_id
                if sub_labels[idx] is not None:
                    i["applianceIPs"][1]["label"] = sub_labels[idx]
                i["applianceIPs"][1]["zone"] = zone_id
                i["applianceIPs"][1]["vrf"] = seg_id

        appliancePostBySp(RestURL.DEPLOYMENT, self.output, sps)



    def enableRegionalRouting(self, enable=True):
        self.step.genStep("%s Regional Routing on GMS." % ('Enable' if enable else 'Disable'))
        overlay_manager_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_manager_settings['enableInterRegionRouting'] = enable
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_manager_settings)

    def removeRegions(self):
        self.step.genStep("Remove regions: %s." % self.regions)
        rest_data = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in rest_data:
                if region == data['regionName']:
                    self.step.genStep("Remove region: %s." % region)
                    deleteGmsRestSession(GmsRestURL.REGION_DELETE % str(data['regionId']))

    def addRegions(self):
        self.step.genStep("Add regions %s." % self.regions)
        for region in self.regions:
            postGmsRestSession(GmsRestURL.REGIONS_NAME, {"regionName": region})

    def unassignRegions(self):
        sp_region = []
        self.step.genStep("Unassign regions to appliances.")
        for nepk in self.nepks:
            sp_region.append({"nePk":nepk,"regionId":"0"})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def assignRegions(self,nepks=[],add_regions=[]):
        self.step.genStep("Assign Regions to appliances.")
        sp_region = []
        region_id = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in add_regions:
            for data in regions_rest:
                if region == data['regionName']:
                    region_id.append(data['regionId'])
        for nepk in nepks:
            #sp_region[nepk] = region_id[0]
            sp_region.append({"nePk": nepk, "regionId": region_id[0]})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)



    def configHub(self, nepks = []):
        self.step.genStep("Configure HA appliances as Hub")
        for nepk in nepks:
            json_data={
              "id": "%s" % nepk,
              "networkRole": 1,
              "site": "",
              "sitePriority": 0
            }
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, json_data)

    def unconfigHub(self, nepks = []):
        self.step.genStep("Configure HA appliances as Hub")
        for nepk in nepks:
            json_data = {
                "id": "%s" % nepk,
                "networkRole": 0
            }
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, json_data)


    def verifyRoutingPeers(self):
        sp_names = ['a', 'b', 'c', 'd', 'f', 'e']
        act_routing_peers = []
        self.step.genStep("Get Routing Peers using REST API.")
        for name in sp_names:
            peers = []
            peers_rest = applianceGetByIndex(RestURL.SUBNETS_STATE_PEERSINFO, name)
            for pr in peers_rest:
                peers.append(pr['peerName'])
            act_routing_peers.append(peers)

        for i, peers in enumerate(act_routing_peers):
            self.step.genStep("Verify routing peers on appliance %s." % sp_names[i])
            act_routing_peers[i].sort()
            self.exp_routing_peers[i].sort()
            self.step.genInfo("Routing Peers: act: %s, exp: %s." % (act_routing_peers[i], self.exp_routing_peers[i]))
            assert_equal(act_routing_peers[i], self.exp_routing_peers[i])


    def formatRoutes(self, ips, ip_version='ipv4'):
        """
        Format IP addresses into route CIDR notation.

        Args:
            ips: List of IP addresses to format
            ip_version (str): IP version - 'ipv4' or 'ipv6'. Defaults to 'ipv4'.

        Returns:
            List of formatted routes
        """
        routes = []

        if ip_version.lower() == 'ipv4':
            # IPv4: Extract first 3 octets and append 0/24
            # Example: <redacted-ip> -> <redacted-ip>/24
            list(map(lambda x: routes.append(re.findall(r'.*\.', x)[0] + '0/24'), ips))
        elif ip_version.lower() == 'ipv6':
            # IPv6: Extract first 4 hextets and append ::/64
            # Example: <redacted-ip> -> <redacted-ip>/64
            for ip in ips:
                # Remove any existing subnet mask
                ip_addr = ip.split('/')[0]
                # Split by colons and take first 4 hextets
                parts = ip_addr.split(':')
                if len(parts) >= 4:
                    route = ':'.join(parts[:4]) + ('::/64')
                else:
                    # If compressed notation, expand and format
                    route = ip_addr + '/64'
                routes.append(route)

        self.step.genInfo("Routes (%s): %s." % (ip_version.upper(), routes))
        return routes

    def verifyRoutes(self, nepk, exp_routes, attributes, segment="0",num=1,iter=30):
        self.step.genStep("Verify routes %s with attributes %s num %s exist." % (exp_routes, attributes, num))
        # segment id for Default segment is '0'
        #segment = '0'
        for iter in range(iter):
            logging.info("Iteration #%s:" % (iter + 1))
            flag = 1
            #routes = getGmsRestSession(GmsRestURL.SUBNETS_FALSE_NEPK % nepk)['subnets'][segment]['entries']
            routes = getGmsRestSession(GmsRestURL.SUBNETS_ALL_FALSE_NEPK % nepk)['subnets'][segment]['entries']
            logger.info("All routes: %s" % routes)
            act_routes_attributes = [[] for x in range(num)]
            for i, route in enumerate(exp_routes):
                logging.info("Expected route %s: %s" % (i, route))
                routes_act = [x for x in routes if route.lower() == x['state']['prefix']]
                self.step.genInfo("Act routes: %s." % routes_act)
                if len(routes_act) < num:
                    flag = 0
                    break
                assert_true(len(routes_act) == num)

                # Trim routes
                for n in range(num):
                    route_dict = {}
                    for key in list(attributes[n][i].keys()):
                        route_dict[key] = routes_act[n]['state'][key]
                    act_routes_attributes[n].append(route_dict)
            if flag == 0:
                time.sleep(5)
                continue
            break

        if flag == 0:
            assert_true(False, "Route verification failed: less than expected number of routes")
        if num:
            act = []
            exp = []
            list(map(lambda x: act.extend(x), act_routes_attributes))
            list(map(lambda x: exp.extend(x), attributes))
            # act.sort()
            # exp.sort()
            act = sorted(act, key=sort_key_func)
            exp = sorted(exp, key=sort_key_func)
            self.step.genInfo("Act attr: %s, exp attr: %s." % (act, exp))
            logging.info("act == exp: %s" % (act == exp))
            assert_equal(act, exp)

    def addStaticRoutes(self, ip_version='ipv4', static_routes=[]):
        """
        Add static routes on appliances.

        Args:
            ip_version (str): IP version - 'ipv4' or 'ipv6'. Defaults to 'ipv4'.
        """
        nexthop = (('0.0.0.0')) if ip_version.lower() == 'ipv4' else ('::')
        route_type = 'IPv4' if ip_version.lower() == 'ipv4' else 'IPv6'
        interface = 'wan0' if ip_version.lower() == 'ipv4' else 'wan0:1'

        for i, route in enumerate(static_routes):
            self.step.genStep("Add static %s route %s on appliance %s." % (route_type, route, self.sps[i]['name']))
            # self.spsessions[i].execute("subnet %s segment Default nexthop %s interface %s" % (route, nexthop, interface))
            self.spsessions[i].execute("subnet %s nexthop %s interface %s" % (route, nexthop, interface))

    def delStaticRoutes(self, ip_version='both'):
        """
        Delete static routes on appliances.

        Args:
            ip_version (str): IP version - 'ipv4', 'ipv6', or 'both'. Defaults to 'both'.
        """
        for i, spsession in enumerate(self.spsessions):
            self.step.genStep("Delete static routes on appliance %s." % self.sps[i]['name'])
            subnets = spsession.execute("show subnet dump")

            # IPv4 pattern: matches IPv4 addresses (e.g., <redacted-ip>/24 via <redacted-ip>)
            ipv4_with_nexthop = re.findall('([0-9./]+|default) via ([0-9.]+).*CFG', subnets)
            ipv4_without_nexthop = re.findall(r'^([0-9./]+|default) dev.*CFG', subnets, re.M)

            # IPv6 pattern: matches IPv6 addresses (e.g., <redacted-ip>/32 via ::)
            ipv6_with_nexthop = re.findall('([0-9a-fA-F:./]+) via ([0-9a-fA-F:]+).*CFG', subnets)
            ipv6_without_nexthop = re.findall(r'^([0-9a-fA-F:./]+) dev.*CFG', subnets, re.M)

            cfg_subnets = []
            if ip_version.lower() in ['ipv4', 'both']:
                cfg_subnets.extend(ipv4_with_nexthop + ipv4_without_nexthop)
            if ip_version.lower() in ['ipv6', 'both']:
                cfg_subnets.extend(ipv6_with_nexthop + ipv6_without_nexthop)

            for sub in cfg_subnets:
                if len(sub) == 2:
                    spsession.execute(
                        "no subnet %s nexthop %s" % ((('0.0.0.0/0')) if sub[0] == 'default' else sub[0], sub[1]))
                else:
                    spsession.execute("no subnet %s" % ((('0.0.0.0/0')) if sub == 'default' else sub))

    def config_bgp_on_sp(self, sp, vrfname="Default", **data):
        d = {"rtr_id": "", "graceful_restart_en": "false", "enable": "true", "enable_gms_marked": "false",
             "max_restart_time": 120, "log_nbr_msgs": "true", "remote_as_path_advertise": "true", "asn": 100,
             "stale_path_time": 150}
        if data != {}:
            d.update(data)
        vrf_id = self.get_segment_id(vrfname)
        url = "bgp/config/vrfs/{}/system".format(vrf_id)
        o = appliancePostBySp(url, d, sp)
        self.step.genInfo("{}".format(o))

    def config_bgp_neighbor_on_sp(self, sp, vrfname=None, data=None):
        if vrfname is None:
            vrfname = "Default"
        vrf_id = self.get_segment_id(vrfname)
        url = f"bgp/config/vrfs/{vrf_id}/neighbor"
        d = applianceGetBySp(url, sp)
        d[data['self']] = data
        self.step.genInfo("{}".format(d))
        o = appliancePostBySp(url, d, sp)
        self.step.genInfo("{}".format(o))

    def validate_bgp(self, sp, ip):
        output = applianceGetBySp(RestURL.BGP_STATE, sp)
        for i in output["neighbor"]["neighborState"]:
            if ip in i.values():
                self.step.genStep(
                    "verify bgp neighbour state in EC: expected: %s Actual:%s" % ("Established", i["peer_state_str"]))
                assert_true(i["peer_state_str"], "Established")

    def unconfig_bgp_neighbor_on_sp(self, sp, vrfname=None, nbr_ip=None):
        if vrfname is None:
            vrfname = "Default"
        vrf_id = self.get_segment_id(vrfname)
        url = "bgp/config/vrfs/{}/neighbor".format(vrf_id)
        if nbr_ip is not None:
            url += "/%s" % nbr_ip
        o = applianceRestDeleteBySp(url, sp)
        self.step.genInfo("{}".format(o))

    def unconfig_bgp_on_sp(self, sp, vrfname=None):
        if vrfname is None:
            vrfname = "Default"
        data = {"enable": False}
        vrf_id = self.get_segment_id(vrfname)
        url = "bgp/config/vrfs/{}/system".format(vrf_id)
        o = appliancePostBySp(url, data, sp)
        self.step.genInfo("{}".format(o))

    def bgp_cleanup(self, bgp_data):
        sp_index = 0
        for ec, bg in bgp_data.items():
            lst_index = 0
            self.step.genStep("Unconfigure BGP on appliance %s from vrf %s" % (ec, self.default_vrf))
            for i in bg["nbr"]:
                logger.info(i)
                self.unconfig_bgp_neighbor_on_sp(self.sps[5], vrfname=self.default_vrf, nbr_ip=i["ip"])
                lst_index = lst_index + 1
            self.unconfig_bgp_on_sp(self.sps[5], vrfname=self.default_vrf)
            sp_index = sp_index + 1

    # def vr_config_clean(self):
    #     """Delete ipsec vpn and bgp config in all routers """
    #     for vr in self.vrs:
    #         self.clear_buffer(vr["vr_sess"])
    #         self.step.genStep("deleting configuration in %s" % vr["name"])
    #         vr["vr_sess"].execute("config terminal\n")
    #         vr["vr_sess"].execute("delete vpn\n")
    #         vr["vr_sess"].execute("delete policy prefix-list\n")
    #         vr["vr_sess"].execute("delete policy\n")
    #         vr["vr_sess"].execute("delete protocols\n")
    #         vr["vr_sess"].execute("delete interfaces vti\n")
    #         vr["vr_sess"].execute("delete interfaces loopback\n")
    #         out = vr["vr_sess"].execute("commit\n")
    #         time.sleep(2)
    #         if "Commit failed" in out:
    #             vr["vr_sess"].execute("exit discard\n")
    #         else:
    #             vr["vr_sess"].execute("save\n")
    #             time.sleep(2)
    #             vr["vr_sess"].execute("exit\n")



    def appliance_reboot(self, index=0):
        self.spsessions[index].execute("wr m")
        self.spsessions[index].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[index]])
        self.step.genStep("Wait 50 seconds to reboot spa")
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.spsessions[index].close()
        self.spsessions[index] = ApplianceSession(self.sps[index])

    def tearDown(self):
        try:
            # self.tearDown_Case()

            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs_info)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)