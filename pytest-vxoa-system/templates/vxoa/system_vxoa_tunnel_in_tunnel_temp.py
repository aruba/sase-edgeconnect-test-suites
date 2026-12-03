from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import os

class SystemVxoaTunnelInTunnelTemp(SystemVxoaVRFTemp,FlowsHelpers):
    """
    Temp file to configure tunnel in tunnel feature, contains functions to add and verify below
    1. Configure deployment
    2. Configure overlay and apply
    3. Configure related routes, zones
    4. Send traffic and verify it is allowed
    5. Configure security policy to allow
    6.configure ipsec and vti in router
    7.configure vti tunnel in ec's

     author: shankar
    """
    #Overload the "init" method to initialize or change variable
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tg_names = ["SQA-AUTO14-TGA1", "SQA-AUTO14-TGA2","SQA-AUTO14-TGB1","SQA-AUTO14-TGC1","SQA-AUTO14-TGD1"]
        self.sp_names = ["SQA-AUTO14-ECVA1", "SQA-AUTO14-ECVA2","SQA-AUTO14-ECVB1","SQA-AUTO14-ECVC1","SQA-AUTO14-ECVD1"]
        self.vr_names = ["SQA-AUTO14-VR1", "SQA-AUTO14-VR2", "SQA-AUTO14-VR3", "SQA-AUTO14-VR4", "SQA-AUTO14-VR5", "SQA-AUTO14-VR6", "SQA-AUTO14-VR7","SQA-AUTO14-VR8","SQA-AUTO14-VR9"]
        self.vti_data={}
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
    #Overload the "after" method for some special cases
    def after(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.init()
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
        self.wan0_label = self.wan_labels[self.drive_data["all_wan_labels"][2]]
        self.wan1_label = self.wan_labels[self.drive_data["all_wan_labels"][3]]
        self.vti_lable = self.wan_labels[self.drive_data["all_wan_labels"][0]]
        self.vti1_lable = self.wan_labels[self.drive_data["all_wan_labels"][1]]
        self.acl_name="overlayAcl"
        self.nepks =[]
        for ne in self.sp_names:
            netpk = self.gmsrest.getAppliancesNepk(ne)
            self.nepks.append(netpk)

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

    def addOverlays(self):
        match={"overlayAcl": "{\"data\":{\"Overlay_Tunnel_In_Tunnel\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}
        overlay_data = {"name": self.overlay_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": match,
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.vti_lable], "backup": [self.wan0_label]},
                        "bondingPolicy": "1",
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}
                        }
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(overlay_data)

    def update_deployment_lable(self,session,interface,label):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, session)
        for i in json_data["modeIfs"]:
            if i["ifName"]==interface:
                logger.info(i["applianceIPs"][0]["label"])
                i["applianceIPs"][0]["label"]=label
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, session)


    def sendTraffic(self,dst):
        if self.traffic_type == "ping":
            self.step.genInfo("Start send ping traffic")
            self.tg_client["tgsess"].execute("killall ping")
            time.sleep(2)
            self.tg_client["tgsess"].execute("nohup ping %s &" % dst)
        else:
            self.step.genInfo("Start send tcp traffic")
            self.tg_server["tgsess"].execute("killall iperf")
            self.tg_client["tgsess"].execute("killall iperf")
            time.sleep(2)
            self.tg_server["tgsess"].execute("nohup iperf -p 6000 -s &")
            self.tg_client["tgsess"].execute("nohup iperf -c %s -p 6000 -t 200 &" % dst)



    def getFlowDetailRestByIPs(self, col=17, val="2401", ips=[], sps=None):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_get = []
        if len(ips) == 0:
            flows = [x for x in applianceGetBySp(RestURL.FLOWS, sps)["flows"] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGetBySp(RestURL.FLOWS, sps)["flows"] if val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        for flow in flows:
            details = {}
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sps)
            for info in raw_info:
                for tab in list(info.keys()):
                    if tab != "General":
                        continue
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = " ".join(
                                    str(dtl[key]).replace("<br>", " ").split())
            flows_get.append(details)
        logger.info(flows_get)
        return flows_get

    def verify_passthrough_tunnel_status(self,data):
        logger.info("verifying passthrough tunnel status")
        inx = 0
        for key,val in data.items():
            for i in val:
                output=applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_ALIASES+"?limit=5&matchingAlias=%s" % i["name"],self.sps[inx])
                tun_id=output[0]["id"]
                state = applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_STATE + "?state=up", self.sps[inx])
                self.step.genStep("verify passthrough tunnel in up state: expected: %s " % (tun_id))
                assert_true(tun_id in state)
            inx=inx+1

    def addvticonfig(self,vti_data):
        inx = 0
        for sp, data in vti_data.items():
            vti_data = {}
            for name, val in data.items():
                vti_data[name] = {
                    "admin": True,
                    "auto_distribute": True,
                    "behindNAT": "none",
                    "gms_marked": False,
                    "ipaddr": val[0],
                    "ipaddr_alias": val[1],
                    "label": val[2],  # get label function to be added
                    "label_alias": "",
                    "nmask": 30,
                    "nmask_alias": 0,
                    "side": "wan",
                    "tunnel": val[3],
                    "vrf_id": 0,
                    "zone": 0
                }
            appliancePostBySp(RestURL.VTI, vti_data, self.sps[inx])
            inx=inx+1

    def deletevti(self):
        inx = 0
        for ne in self.nepks:
            data=getGmsRestSession(GmsRestURL.APPLIANCE_GET_VTI % ne)
            if len(data) != 0:
                for sp, data in data.items():
                    applianceRestDeleteBySp(RestURL.VTI_DELETE % sp, self.sps[inx])
                inx = inx + 1
            else:
                continue

    def get_vti_config(self, vti,sp):
        output=applianceGetBySp(RestURL.VTI_DELETE % vti, sp)
        return output

    def update_vti_config(self, vti,data,sp):
        output=appliancePostBySp(RestURL.VTI_DELETE % vti, data,sp)
        return output

    def delete_passthrough_tunnel(self,tunnel_data):
        inx = 0
        for ses,data in tunnel_data.items():
            for i in data:
                url = RestURL.THIRD_PARTY_TUNNELS_ALIASES + "?limit=1&matchingAlias=%s" % i["name"]
                name=applianceGetBySp(url,self.sps[inx])
                if len(name) !=0:
                    applianceRestDeleteBySp(RestURL.TUNNELS_ID % name[0]["id"] ,self.sps[inx])
                else:
                    continue
            inx=inx+1

    def vr_config_clean(self):
        """Delete ipsec vpn and bgp config in all routers """
        for vr in self.vrs:
            self.clear_buffer(vr["vr_sess"])
            self.step.genStep("deleting configuration in %s" %vr["name"])
            vr["vr_sess"].execute("config\n")
            vr["vr_sess"].execute("delete vpn\n")
            vr["vr_sess"].execute("delete policy prefix-list\n")
            vr["vr_sess"].execute("delete policy\n")
            vr["vr_sess"].execute("delete protocols\n")
            vr["vr_sess"].execute("delete interfaces vti\n")
            vr["vr_sess"].execute("delete interfaces loopback\n")
            out=vr["vr_sess"].execute("commit\n")
            time.sleep(2)
            if "Commit failed" in out:
                vr["vr_sess"].execute("exit discard\n")
            else:
                vr["vr_sess"].execute("save\n")
                time.sleep(2)
                vr["vr_sess"].execute("exit\n")

    def config_vr_bgp(self):
        cwd = os.getcwd().split("/")
        full_path = "/".join(cwd[:len(cwd)])
        self.conf_file_path = full_path+"/testsuites/system/vxoa/Tunnel_In_Tunnel/"
        for vr in self.vrs:
            self.clear_buffer(vr["vr_sess"])
            vr["vr_sess"].execute("config")
            self.step.genStep("adding configuration in %s" %vr["name"])
            f = open(self.conf_file_path+vr["name"]+".txt", "r")
            for cmd in f.readlines():
                vr["vr_sess"].execute(cmd)
                logger.info(cmd)
            out=vr["vr_sess"].execute("commit\n")
            time.sleep(4)
            if "Commit failed" in out:
                vr["vr_sess"].execute("exit discard\n")
            else:
                vr["vr_sess"].execute("save\n")
                time.sleep(2)
                vr["vr_sess"].execute("exit\n")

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
        #self.restoreLabels()
        self.step.genStep("Apply overlay to appliances. %s" % self.apply_overlays)
        overlays = self.gmsrest.getOverlays()
        for ol,nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x["name"] == ol][0]["id"]
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i,ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x["hostName"].lower().endswith(ne)][0]["id"]
            self.gmsrest.addApplyOverlays(nepk=nepk, overlayid=id)
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=num_tunnels, loops=60, interval=15)

    def configureSecurityPolicies(self, secmaps = {}, sps = None):
        appliancePostBySp(RestURL.SECURITY_MAPS, secmaps, sps)
        time.sleep(120)

    def updateZoneForDeployment(self, sps = None, interface_name=[], zone_value=0):
        deployment = applianceGetBySp(RestURL.DEPLOYMENT, sps)

        for interface in deployment["modeIfs"]:
            if interface["ifName"] in interface_name:
                interface["applianceIPs"][0]["zone"] = zone_value

        ret = appliancePostBySp(RestURL.DEPLOYMENT, deployment, sps)
        self.step.genInfo("Post API return value: %s" % ret)

    def configureSec(self, sps=None, data_list = ["1_0", "0_1"]):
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

    def update_default_rtmap(self,appliance):
        "update reoute redistrubution maps of subnet share,bgp_inbound and bgp_outbound"
        subshare_out_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, appliance)
        subshare_out_maps["default_rtmap_to_subsh"]["prio"]["65525"]["set"]["action"]="deny"
        subshare_out_maps["default_rtmap_to_subsh"]["prio"]["65535"]["set"]["action"] = "deny"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, subshare_out_maps, appliance)

        # update bgp inbound redistribution
        bgp_inbound=applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN,appliance)
        bgp_inbound["default_rtmap_bgp_inbound_br"]["prio"]["65535"]["set"]["action"] = "deny"
        bgp_inbound["default_rtmap_bgp_inbound_pe"]["prio"]["65535"]["set"]["action"] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_inbound,appliance)

        # update bgp outbound redistribution
        bgp_outbound=applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_OUT,appliance)
        # update bgp outboung br
        bgp_outbound["default_rtmap_bgp_outbound_br"]["prio"]["65485"]["set"]["action"] = "deny"
        bgp_outbound["default_rtmap_bgp_outbound_br"]["prio"]["65495"]["set"]["action"] = "deny"
        bgp_outbound["default_rtmap_bgp_outbound_br"]["prio"]["65505"]["set"]["action"] = "permit"
        bgp_outbound["default_rtmap_bgp_outbound_br"]["prio"]["65515"]["set"]["action"] = "deny"
        bgp_outbound["default_rtmap_bgp_outbound_br"]["prio"]["65525"]["set"]["action"] = "deny"
        bgp_outbound["default_rtmap_bgp_outbound_br"]["prio"]["65535"]["set"]["action"] = "permit"
        #update bgp outboung pe
        bgp_outbound["default_rtmap_bgp_outbound_pe"]["prio"]["65485"]["set"]["action"] = "deny"
        bgp_outbound["default_rtmap_bgp_outbound_pe"]["prio"]["65495"]["set"]["action"] = "deny"
        bgp_outbound["default_rtmap_bgp_outbound_pe"]["prio"]["65505"]["set"]["action"] = "permit"
        bgp_outbound["default_rtmap_bgp_outbound_pe"]["prio"]["65515"]["set"]["action"] = "deny"
        bgp_outbound["default_rtmap_bgp_outbound_pe"]["prio"]["65525"]["set"]["action"] = "permit"
        bgp_outbound["default_rtmap_bgp_outbound_pe"]["prio"]["65535"]["set"]["action"] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_OUT,bgp_outbound, appliance)


    def get_underlay_tunnel_data(self,tun_name,appliance):
        data=applianceGetBySp(RestURL.TUNNEL_ALIASES_ID % tun_name,appliance)
        logger.info(data)
        id=data[0]["id"]
        out=applianceGetBySp(RestURL.TUNNELS_ID % id,appliance)
        return out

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
        d= applianceGetBySp(url,sp)
        d[data['self']]=data
        self.step.genInfo("{}".format(d))
        o = appliancePostBySp(url, d, sp)
        self.step.genInfo("{}".format(o))

    def validate_bgp(self,sp,ip):
        output=applianceGetBySp(RestURL.BGP_STATE,sp)
        for i in output["neighbor"]["neighborState"]:
            if ip in i.values():
                self.step.genStep("verify bgp neighbour state in EC: expected: %s Actual:%s" % ("Established",i["peer_state_str"]))
                assert_true(i["peer_state_str"],"Established")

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

    def bgp_cleanup(self,bgp_data):
        sp_index = 0
        for ec,bg in bgp_data.items():
            lst_index = 0
            self.step.genStep("Unconfigure BGP on appliance %s from vrf %s" % (ec, self.default_vrf))
            for i in bg["nbr"]:
                logger.info(i)
                self.unconfig_bgp_neighbor_on_sp(self.sps[sp_index], vrfname=self.default_vrf, nbr_ip=i["ip"])
                lst_index=lst_index+1
            self.unconfig_bgp_on_sp(self.sps[sp_index], vrfname=self.default_vrf)
            sp_index=sp_index+1


    # def tearDown_Case(self):
    #     pass
    #
    def add_gms_interface_label(self):
        data={
          "wan": {
            "1": {
              "name": self.drive_data["all_wan_labels"][2],
              "active": True,
              "topology": 0
            },
            "2": {
              "name": self.drive_data["all_wan_labels"][3],
              "active": True,
              "topology": 0
            },
            "3": {
              "name": "LTE",
              "active": True,
              "topology": 2
            },
            "6": {
              "name": self.drive_data["all_wan_labels"][5],
              "active": True,
              "topology": 0
            },
            "7": {
              "name": self.drive_data["all_wan_labels"][4],
              "active": True,
              "topology": 0
            },
            "9": {
              "name": self.drive_data["all_wan_labels"][0],
              "active": True,
              "topology": 0
            },
            "11": {
              "name": self.drive_data["all_wan_labels"][1],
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

    def clear_buffer(self,*child):
        for s in child:
            try:
                s.sendline(' ')
                s.sendline('')
                time.sleep(4)
                s.read_nonblocking(1000000,2)
            except pexpect.TIMEOUT:
                pass
            finally:
                s.prompt(1)

    def tearDown(self):
        try:
            #self.tearDown_Case()
            clearAllVRInfo(self.vrs)
            self.step.genStep("Restore all settings.")
            if len(self.tgs) > 0:
                for tgs in self.tgs:
                    tgs["tgsess"].execute("killall ping")
                    tgs["tgsess"].execute("killall iperf")

            clearAllTgInfos(self.tgs_info)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
