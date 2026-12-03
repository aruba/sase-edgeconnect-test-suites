import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from api.common.gms_apmgm_dependency import *
from datetime import *
import time

class SystemNetskopeOrchTemp(SystemVxoaTemp, FlowsHelpers, object):
    """
    This is a template for netskope orchestration testcases.
    author: Nithya Veluswamy

    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Task ID : TE-1330
    Supported version: 9.3.x.x +

    """
    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.sps = ApMgmGlobals.getallAppliance()
        testbedname = os.environ['PYUNIT_TESTBED']
        self.spa = self.sps[0]['name']
        self.spb = self.sps[1]['name']
        self.spc = self.sps[2]['name']
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.flow_src_ip1 = self.tb_params['TGA2-ETH1']
        self.flow_src_ip2 = self.tb_params['TGB1-ETH1']
        self.flow_src_ip3 = self.tb_params['TGA1-ETH1']
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
        self.flow_dst_ip5 = self.drive_data['flow_dst_ip'][4]
        self.flow_dst_ip6 = self.drive_data['flow_dst_ip'][5]
        self.app_location = self.drive_data["app_location"]
        self.app_location1= self.drive_data["app_location1"]
        self.app_location2 = self.drive_data["app_location2"]
        self.app_location3 = self.drive_data["app_location3"]

        self.url1 = "https://" + self.flow_dst_ip1
        self.url2 = "https://" + self.flow_dst_ip2
        self.url3 = "https://" + self.flow_dst_ip3
        self.url4 = "https://" + self.flow_dst_ip4
        self.url5 = "https://" + self.flow_dst_ip5
        self.url6 = "https://" + self.flow_dst_ip6
        self.HA_apps = [self.spa,self.spb]
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.HA_apps[0])
        self.nepk2 = self.gmsrest.getAppliancesNepk(self.HA_apps[1])
        self.ns_appls = [self.spa,self.spb,self.spc]
        self.ports = self.drive_data['ports']
        self.loopback_orch = self.drive_data["loopback_orch"]
        self.loopback_orch_pool = self.loopback_orch[0]
        self.loopback_orch_label = self.loopback_orch[1]
        self.netskope_subscription = self.drive_data["netskope_subscription"]
        self.netskope_token_name = self.netskope_subscription[0]
        self.netskope_token_key = self.netskope_subscription[1]
        self.netskope_domain = self.netskope_subscription[2]
        self.netskope_polling_interval = self.netskope_subscription[3]
        self.netskope_primary_labels = self.drive_data["netskope_primary_labels"]
        self.netskope_backup_labels = self.drive_data["netskope_backup_labels"]
        self.netskope_secondary_labels = self.drive_data["netskope_secondary_labels"]
        if self.netskope_backup_labels == ['']:
            self.netskope_backup_labels = []
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        self.tgs = testbed.TGs()
        self.tgs_name = [self.tgs[3]['name'], self.tgs[2]['name']]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
        self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
        self.beyond9600 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0444')))
        self.gms_beyond960 = compareGMSVersion('9.6.0')
        self.init()  # Testcase specific init will override this
	    #2410 E CamelBack Rd,Phoenix,Arizona,85016,US
        self.step.genInfo("Completed Initial setup")

    def _add_Lan_WAN_label(self, interface=None,sp=None,lable=None,type=None ):
        label_id=self.get_label_id(label_names=[lable], int_type=type)
        self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        status=False
        for j,i in enumerate(self.output["modeIfs"]):
            if i["ifName"] == interface:
                self.output["modeIfs"][j]["applianceIPs"][0]["label"]=label_id[0]
                status=True
            else:
                continue
        appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
        return status

    def tearDown_Case(self):
        pass


    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.tearDown_Case()
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            self.wanem_session.close()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def check_connectivity_netskope(self, expected="up"):
        self.step.genInfo("Checking netskope connectivity")
        status_dict = {1: "up", 0: "down"}
        output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_CONNECTIVITY)
        status = output['connectivity']
        if status_dict[status] == expected:
            return True
        return False

    def check_subscription(self, cloud=None, username=None, partnerkey=None, domain=None):
        subscription_data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_SUBSCRIPTION)
        if cloud == subscription_data["cloud"] and username == subscription_data["username"] and partnerkey == subscription_data["partnerKey"] and domain == subscription_data["domain"]:
            return True
        else:
            return False

    def subscribe_netskope(self, data=None, tokenname=None, tokenkey=None, domain=None, polling_interval=600, check_connectivity=True, max_delay=180, interval=10):
        self.step.genStep("Configuring netskope subscription")
        if tokenname is None:
            tokenname = self.netskope_token_name
        if tokenkey is None:
            tokenkey = self.netskope_token_key
        if domain is None:
            domain = self.netskope_domain
        if data is None:
            data = {
                "username": tokenname,
                "apiToken": tokenkey,
                "domain": domain
            }
        data1 = {"pollingInterval": polling_interval}

        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_SUBSCRIPTION, data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_POLLINGINTERVAL, data1)
        if check_connectivity:
            delay = 0
            while delay < max_delay:
                status = self.check_connectivity_netskope()
                if status:
                    self.step.genInfo("netskope subsciption successful and connectivity is UP")
                    break
                self.step.genInfo("Waiting for netskope connectivity to be UP...")
                time.sleep(interval)
                delay += interval
            if not status:
                raise Exception("netskope connectivity is down after %s seconds. netskope subsciption Failed" % str(max_delay))
        else:
            self.step.genInfo("netskope subsciption activated.")

    def delete_netskope_subscription(self):
        self.step.genStep("Deleting netskope subscription")
        timeout = 300
        timer = 0
        while(True):
            try:
                deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_SUBSCRIPTION)
                self.step.genInfo("netskope subscription deleted")
                break
            except:
                if timer >= timeout:
                    logging.info("Failed to delete netskope Subscription")
                    break
                logging.info("Waiting for 60 seconds before trying to delete again")
                time.sleep(60)
                timer += 60

    def create_netskope_bio(self):
        BIOdetail = {'name': "netskopeBIO",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["sp_netskope"],
                                        "localBreakout": None},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_netskopeBIO\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        time.sleep(300)
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def apply_netskope_bio(self):
        self.step.genStep("Creating netskope overlay and applying it.")
        for i in range(10):
            connected = self.check_connectivity_netskope()
            if not connected:
                self.step.genInfo("Looping.. netskope connectivity is still not up.")
                time.sleep(12)
            else:
                break
        if not connected:
            raise Exception("netskope connectivity is Down. so can't create a BIO with netskope")
        else:
            self.applyBIO(BIO="netskopeBIO")
            time.sleep(180) # waiting for config to get pushed
            self.step.genInfo("netskope Overlay applied")

    def pause_netskope_orchestration(self, pause=True):
        data = {"paused": pause}
        self.step.genStep("Pausing/Unpausing netskope orchestration")
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_PAUSEORCHESTRATION, data)
        self.step.genInfo("netskope orchestration Paused/Unpaused")

    def configure_netskope(self, primary_labels=[], secondary_labels=[], backup_labels=[], ike_version=1, exchange_mode="aggressive", tunnel_setting=None, primary_int_type="wan", backup_int_type="wan", secondary_int_type="wan"):
        self.step.genStep("Configuring netskope interfaces and Tunnel Settings")
        assert len(primary_labels) > 0, "primary_ints can't be None"
        primary_label_ids = self.get_label_id(label_names=primary_labels, int_type=primary_int_type)
        if secondary_labels and secondary_labels != ['']:
            secondary_label_ids = self.get_label_id(label_names=secondary_labels, int_type=secondary_int_type)
        else:
            secondary_label_ids = []
        if backup_labels and backup_labels != ['']:
            backup_label_ids = self.get_label_id(label_names=backup_labels, int_type=backup_int_type)
        else:
            backup_label_ids =[]
        if tunnel_setting is None:
            data = {
                      "interfaces": [
                        primary_label_ids,
                        backup_label_ids,
                        secondary_label_ids
                      ],
                      "tunnelSetting": {
                        "admin": "up",
                        "mode": "ipsec_ip",
                        "autoMaxBandwidthEnabled": True,
                        "ipSecSuiteB":"none",
                          "ikeprf":"auto",
                        "pfs": False,
                      },
                    }
        else:
            data = {
                "interfaces": [
                    primary_label_ids,
                    backup_label_ids,
                    secondary_label_ids
                ],
                "tunnelSetting": tunnel_setting
                }
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_INTERFACES, data)
        time.sleep(120) # waiting for config to get pushed
        self.step.genInfo("netskope interfaces and tunnel settings configured")

    # def enable_netskope_gateway_orchestration(self, enable=True):
    #     self.step.genInfo(" Enabling/Disabling netskope gateway orchestration")
    #     data = {"orchestrate": enable}
    #     postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_ORCHESTRATEGATEWAYOPTIONS, data)
    #     time.sleep(120) # waiting for config to get push
    #     self.step.genInfo("netskope gateway orchestration enabled/disabled")
    #
    # def configure_sub_location(self, data=None, rule_name="auto1", sub_loc_name="sub1", appliances=[], regions=[],
    #                            groups=[], wan_labels=[], lan_labels=[], lan_subnets=[], lan_zones=[], app_loc=True,
    #                            region_loc=False, group_loc=False, all_app=False, all_loc=False, gateway_options=None):
    #     self.step.genStep("configuring sub locations for netskope")
    #     self.enable_netskope_gateway_orchestration()
    #     app_ids = []
    #     temp_lan_zone_ids = []
    #     for app in appliances:
    #         app_ids.append(self.getApplianceID(app))
    #
    #     if wan_labels:
    #         temp_wan_label_ids = self.get_label_id(label_names=wan_labels, int_type="wan")
    #         wan_label_ids = [int(x) for x in temp_wan_label_ids]
    #     else:
    #         wan_label_ids = wan_labels
    #     if lan_labels:
    #         temp_lan_label_ids = self.get_label_id(label_names=lan_labels, int_type="lan")
    #         lan_label_ids = [int(x) for x in temp_lan_label_ids]
    #     else:
    #         lan_label_ids = lan_labels
    #     if lan_zones:
    #         zones = self.get_zones()
    #         for lan_zone in lan_zones:
    #             for zone_id, zone_data in zones.items():
    #                 if zone_data['name'] == lan_zone:
    #                     temp_lan_zone_ids.append(zone_id)
    #         lan_zone_ids = [int(x) for x in temp_lan_zone_ids]
    #     else:
    #         lan_zone_ids = lan_zones
    #     if app_loc:
    #         assert len(appliances) > 0, "please provide appliances for location"
    #     if region_loc:
    #         assert len(regions) > 0, "please provide regions for location"
    #     if group_loc:
    #         assert len(groups) > 0, "please provide groups for location"
    #     if gateway_options is None:
    #         gateway_options = {
    #             "xffForwardEnabled": False,
    #             "authRequired": False,
    #             "cautionEnabled": False,
    #             "aupEnabled": False,
    #             "sslScanEnabled": False,
    #             "zappSslScanEnabled": False,
    #             "aupBlockInternetUntilAccepted": False,
    #             "aupForceSslInspection": False,
    #             "aupTimeoutInDays": 0,
    #             "kerberosAuth": False,
    #             "surrogateIP": False,
    #             "idleTimeInMinutes": 0,
    #             "displayTimeUnit": "HOUR",
    #             "surrogateIPEnforcedForKnownBrowsers": False,
    #             "surrogateRefreshTimeInMinutes": 0,
    #             "surrogateRefreshTimeUnit": "HOUR",
    #             "ofwEnabled": False,
    #             "ipsControl": False
    #         }
    #     if data is None:
    #         if self.beyond9200:
    #             data = [
    #                 {
    #                     "id": 1,
    #                     "name": rule_name,
    #                     "appliance": {
    #                         "region": regions,
    #                         "group": groups,
    #                         "nePk": app_ids,
    #                         "all": all_app
    #                     },
    #                     'applianceStr': self.zs_appls[0],
    #                     "location": {
    #                         "wanLabel": wan_label_ids,
    #                         "all": all_loc
    #                     },
    #                     'locationStr': self.netskope_primary_labels[0],
    #                     "subLocationName": sub_loc_name,
    #                     'sublocationStr': str(lan_subnets),
    #                     "subLocation": {
    #                         "lanSubnet": lan_subnets,
    #                         "lanLabel": lan_label_ids,
    #                         "lanZone": lan_zone_ids
    #                     },
    #                     "gatewayOptions": gateway_options,
    #                     'gatewayOptionsStr': str(gateway_options),
    #                     "bandwidthControl": {
    #                         "upBandwidth": 0,
    #                         "dnBandwidth": 0,
    #                         "bwControl": 'userPercent'
    #                     },
    #                     "bandwidthControlStr": "Upload=0%,\nDownload=0%"
    #                 }
    #             ]
    #
    #         else:
    #             data = [
    #                 {
    #                     "id": 1,
    #                     "name": rule_name,
    #                     "appliance": {
    #                         "region": regions,
    #                         "group": groups,
    #                         "nePk": app_ids,
    #                         "all": all_app
    #                     },
    #                     "location": {
    #                         "wanLabel": wan_label_ids,
    #                         "all": all_loc
    #                     },
    #                     "subLocationName": sub_loc_name,
    #                     "subLocation": {
    #                         "lanSubnet": lan_subnets,
    #                         "lanLabel": lan_label_ids,
    #                         "lanZone": lan_zone_ids
    #                     },
    #                     "gatewayOptions": gateway_options,
    #                     "bandwidthControl": {
    #                         "upBandwidth": 0,
    #                         "dnBandwidth": 0,
    #                         "bwControl": 'userPercent'
    #                     }
    #                 }
    #             ]
    #     postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_LOCATIONCONFIG, data)
    #     time.sleep(120)  # waiting for config to get pushed
    #     self.step.genInfo("sub locations for netskope configured")
    #
    # def remove_sub_location(self):
    #     self.step.genStep("Removing sub locations for netskope")
    #     data = []
    #     postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_LOCATIONCONFIG, data)
    #     time.sleep(120) # waiting for config to get pushed
    #     self.enable_netskope_gateway_orchestration(enable=False)
    #     self.step.genInfo("sub locations for netskope removed")

    # def removeAllInterfaceLabels(self):
    #     netskope_config = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_CONFIGURATION)
    #     logging.info(netskope_config)
    #
    #     data = {"interfaces":[[],[]]}
    #     netskope_config.update(data)
    #
    #     postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_CONFIGURATION, netskope_config)


    # def configure_zen_override(self, appliance_name=None, label=None, zen1_ip=None, zen2_ip=None, int_type="wan"):
    #     self.step.genStep("Applying Zen override configuration")
    #     app_id= self.getApplianceID(appliance_name)
    #     label_ids = self.get_label_id(label_names=[label], int_type=int_type)
    #     label_id = label_ids[0]
    #     data = {"ip1": zen1_ip, "ip2": zen2_ip}
    #     postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_REMOTEENDPOINTEXCEPTION % (app_id, label_id), data)
    #     time.sleep(120) # waiting for config to get pushed
    #     self.step.genInfo("Zen override configuration applied.")

    # def delete_zen_override(self, appliance_name=None, label=None, int_type="wan"):
    #     self.step.genStep("Deleting Zen override configuration")
    #     app_id = self.getApplianceID(appliance_name)
    #     label_ids = self.get_label_id(label_names=[label], int_type=int_type)
    #     label_id = label_ids[0]
    #     deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_REMOTEENDPOINTEXCEPTION % (app_id, label_id))
    #     self.step.genInfo("Zen override configuration deleted.")
    #
    # def get_netskope_gateway_options(self):
    #     self.step.genStep("Fetching gateway details for appliances")
    #     app_int={}
    #     gateways = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_GATEWAYOPTIONSAPPLIANCE)
    #     for gateway in gateways:
    #         app_int[gateway['appliance']] = gateway['location']
    #     self.step.genInfo("Gateway details for appliances fetched")
    #     return app_int
    #
    # def get_vpn_location_endpoints(self, appliances=[], loop=10):
    #     self.step.genInfo("Fetching vpn location endpoints")
    #     app_ids = []
    #     for app in appliances:
    #         app_ids.append(self.getApplianceID(app))
    #     endpoints = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_VPNLOCATIONENDPOINTEXCEPTIONSETTING, app_ids)
    #     self.step.genInfo("vpn location endpoints fetched")
    #     return endpoints

    def get_discovered_netskope_ips(self, appliances=[], loop=10, expected=True, tunnel='ipsec'):
        for app in appliances:
            self.nepk = self.gmsrest.getAppliancesNepk(app)
            data = [self.nepk]
            output = postGmsRestSession("thirdPartyServices/netskope/orchestratedList", data)
            tunn_conf = output[0]['ipsecTunnelConfig']
            import json
            res = json.loads(tunn_conf)
            ip1 = res['pops'][0]['gateway']
            ip2 = res['pops'][1]['gateway']
            discovered_ips = [ip1,ip2]
            self.step.genInfo("Appliance: %s ; discovered IPs: %s " % (app,discovered_ips))
            if expected:
                assert len(discovered_ips) > 0, "No discovered zen IPs found"
            self.step.genInfo("Discovered endpoint IPs fetched")
        return discovered_ips

    def create_loopback_orch(self, data=None, vrf_id="0", loopbackpool=None, label=None, zone_id=0,remove_all=False):
        if remove_all == True:
            data = {}
        else:
            self.step.genStep("configuring loopback orchestration")
            if loopbackpool is None:
                loopbackpool = self.loopback_orch_pool
            if label is None:
                label = self.loopback_orch_label
            label_ids = self.get_label_id(label_names=[label], int_type="lan")
            label_id = label_ids[0]
            if data is None:
                if self.gms_beyond960:
                    data = {
                        vrf_id: {
                            'ipv4': {
                                "loopbackPool": loopbackpool,
                                "interfaces": {
                                    "20000": {
                                        "mgmtIp": False,
                                        "label": label_id,
                                        "zone": zone_id
                                    }
                                }
                            }
                        }
                    }
                else:
                    data = {
                        vrf_id: {
                                "loopbackPool": loopbackpool,
                                "interfaces": {
                                    "20000": {
                                        "mgmtIp": False,
                                        "label": label_id,
                                        "zone": zone_id
                                    }
                                }
                        }
                    }
        self.step.genInfo("Loopback orchestration data: %s" % data)
        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, data)
        time.sleep(120) # waiting for config to get pushed
        self.step.genStep("Loopback orchestration configured/removed")

    def enable_netskope_ipsla(self, enable=True):
        if enable:
            self.step.genInfo("Enabling netskope orchestration IPSLA")
        else:
            self.step.genInfo("Disabling netskope orchestration IPSLA")
        data = {'enableIpslaRuleOrchestration': enable}
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_IPSLASETTING, data)

    def configure_netskope_ipsla(self, data=None, destination=None, mon_type="ip-monitor",
            source_int="Loopback_Orch", interval=30, keepalive_interval=5, sampling_window=300, http_timeout=1,
            loss_up="0", loss_down="0", latency_up="0", latency_down='0', thresold_up=2, thresold_down=3,
            metric="metric-or" ):
        self.step.genStep("Configuring Netskope orchestration IPSLA")
        if data is None:
                data= {
                    "enableIpslaRuleOrchestration": True,
                    "type": "ip-monitor",
                    "type": "ip-monitor",
                    "destination": "",
                    "keepAliveInterval": keepalive_interval,
                    "upThreshold": thresold_up,
                    "downThreshold": thresold_down,
                    "interval": interval,
                    "sourceInterface": source_int,
                    "upLoss": loss_up,
                    "downLoss": loss_down,
                    "upLatency": latency_up,
                    "downLatency": latency_down,
                    "samplingWindow": sampling_window,
                    "metricCombination": metric
                }
        self.enable_netskope_ipsla()
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_IPSLARULE, data)
        time.sleep(120)
        self.step.genInfo("Configured netskope orchestration IPSLA")

    def check_ipsla_state(self, sp=None, dest_tunnel=None, expected_status="Up", loop=15, interval=30):
        self.step.genStep("Verifying IPSLA status for netskope tunnels in %s" % sp['name'])
        if sp is None:
            sp = self.sp1
        iter = 1
        loop_flag = True
        time.sleep(interval)
        ipsla_status = {}
        while iter < loop and loop_flag is True:
            ipsla_data = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
            self.step.genInfo(str(ipsla_data))
            if not ipsla_data:
                iter += 1
                time.sleep(interval)
                self.step.genInfo("Looping--%s.. No IPSLA rules seen yet" % iter)
                continue
            for mgr, ipsla_detail in list(ipsla_data.items()):
                if ipsla_detail['curr_status_detail'] == 'Pending 1st Poll':
                    time.sleep(interval)
                    ipsla_data = applianceGetBySp(RestURL.IPSLA_STATE_MANAGERS, sp)
                    continue
            time.sleep(30)
            for mgr, ipsla_detail in list(ipsla_data.items()):
                tunnel_name = ipsla_detail['up_action_type'].split()[3]
                if dest_tunnel is None:
                    ipsla_status[tunnel_name] = ipsla_detail['curr_status']
                else:
                    if dest_tunnel in ipsla_detail['up_action_type']:
                        ipsla_status[tunnel_name] = ipsla_detail['curr_status']
                        break
            loop_flag = False
            for tunnel, status in list(ipsla_status.items()):
                if expected_status != status:
                    self.step.genInfo("Looping..Waiting for all IPSLA to be in %s state" % expected_status)
                    loop_flag = True
                    iter += 1
                    time.sleep(interval)
                    break
        assert len(ipsla_data) > 0, "No IPSLA rules found in %s" % sp['name']
        for tunnel, status in list(ipsla_status.items()):
            assert status == expected_status, "IPSLA for tunnel %s status is not in %s state in %s" % (tunnel, expected_status, sp['name'])
        self.step.genInfo("IPSLA status for netskope tunnels verified in %s. All are in %s state" % (sp['name'], expected_status))

    def check_passthrough_tunnel_state(self, sps=None, tunnel='all', tunnel_type='all', expected_admin_status='up', expected_oper_status='Up - Active', loop=15, interval=60):
        for sp in sps:
            self.step.genStep("Verifying Passthrough tunnel %s status in %s" % (tunnel, sp['name']))
            for i in range(loop):
                try:
                    self.check_tunnel_status(sp=sp, tunnel=tunnel, tunnel_type=tunnel_type, expected_admin_status=expected_admin_status, expected_oper_status=expected_oper_status)
                    success = True
                    break
                except Exception as e:
                    success = False
                    print(e)
                    time.sleep(interval)
                    continue
            assert success is True, "Passthrough tunnel %s is not in expected state %s in %s" %(tunnel, expected_oper_status, sp['name'])
            self.step.genInfo("Passthrough tunnel %s status in %s is in expected state(%s)" % (tunnel, sp['name'], expected_oper_status))

    def associate_appliance_to_netskope(self,appliance_name_list=None,remove_all=False):
        nepk_list = []
        association_list = []
        if remove_all == False:
            if appliance_name_list is None:
                appliance_name_list = self.ns_appls
            for appl_name in appliance_name_list:
                nepk = self.gmsrest.getAppliancesNepk(appl_name)
                nepk_list.append(str(nepk))
                self.step.genInfo("nepk_list is %s" % nepk_list)
            
                association_list.append({"nePk":str(nepk),"priority":1})
            data = {"enabled":association_list}
            
        else:
            data={'enabled':[]}
        self.step.genInfo(data)
        ret = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_NETSKOPE_ASSOCIATION, data)
        self.step.genInfo(ret)
        time.sleep(120)
        self.step.genInfo("Appliance Succesfully associated with/removed from netskope")


    def get_audit_log(self, start_time=None, end_time=None, limit=100, log_level=1,duration=5):
        url = "action?startTime=%d&endTime=%d&limit=%d&logLevel=%d&&"
        if start_time == None and end_time == None:
            end_time = time.time()
            start_time = end_time - duration * 60
        result = getGmsRestSession(url % (start_time * 1000, end_time * 1000, limit, log_level))
        end_date_time = datetime.fromtimestamp(end_time).strftime("%Y-%m-%d %H:%M:%S")
        start_date_time = datetime.fromtimestamp(start_time).strftime("%Y-%m-%d %H:%M:%S")
        self.step.genInfo("Start Time:%s,End Time:%s" % (start_date_time,end_date_time))
        for log in result:
            self.step.genInfo(log)
        return result

    def verify_netskope_association_auditlog(self,AuditLog):
        Name1 = "Netskope appliance association"
        Name2 = "Updated appliance to Netskope association"
        Name3 = "Get Netskope IPSec Pops"
        Name4 = "Select Netskope IPSec Pops"
        Name5 = 'Add IPSec tunnel entry to Netskope'
        Name6 ="Add Netskope IPSec tunnel for interface label LTE"
        Name7 = "Add Netskope IPSec tunnel for interface label INET1"

        flag1,flag2,flag3,flag4,flag5 = 0,0,0,0,0
        for log in AuditLog:
            if  Name1 == log['name'] and Name2 in log['result'] and log['completionStatus'] == True:
                flag1 = 1
            if Name3 in log['description'] and log['completionStatus'] == True:
                flag2 = 1
            if Name4 == log['description'] and Name4 in log['name'] and log['completionStatus'] == True:
                flag3 = 1
            if Name5 in log['name'] and Name6 in log['result'] and log['completionStatus'] == True:
                flag4 = 1
            if Name5 in log['name'] and Name7 in log['result'] and log['completionStatus'] == True:
                flag5 = 1
        if flag1 == 1 and flag2 == 1 and flag3 == 1 and flag4 == 1 and flag5 == 1:
            self.step.genInfo("Netskope Association Audit Log Found")
        self.step.genInfo("flag1 is %s flag2 is %s flag3 is %s flag4 is %s flag5 is %s" % (flag1,flag2,flag3,flag4,flag5))
        assert_true (flag1 == 1 and flag2 == 1 and flag3 == 1 and flag4 == 1 and flag5 == 1,
                     "Netskope Association Audit Log NOT Found")

    def verify_netskope_association_removal_auditlog(self,AuditLog):
        Result1 ='Updated appliance to Netskope association'
        Name1 = "Netskope appliance association"

        Name2 = "Delete IPSec tunnel entry from Netskope"
        nepk2 = self.nepk1

        nepk3 = self.nepk2

        Name4='Delete pass through tunnels'

        flag1,flag2,flag3,flag4,flag5 = 0,0,0,0,0
        for log in AuditLog:
            if Result1 in log['result'] and log['name'] == Name1 and log['completionStatus'] == True:
                flag1 = 1
            if Name2 in log['name'] and nepk2 in log['nepk'] and log['completionStatus'] == True:
                flag2 = 1
            if Name2 in log['name'] and nepk3 in log['nepk'] and log['completionStatus'] == True:
                flag3 = 1
            if Name4 in log['name'] and nepk2 in log['nepk'] and log['completionStatus'] == True:
                flag4 =1
            if Name4 in log['name'] and nepk3 in log['nepk'] and log['completionStatus'] == True:
                flag5 = 1
        if flag1 == 1 and flag2 == 1 and flag3 == 1 and flag4 ==1 and flag5 == 1:
            self.step.genInfo("Netskope Association Removal found in AuditLog")
        self.step.genInfo("flag1 is %s flag2 is %s flag3 is %s flag4 is %s flag5 is %s" %
            (flag1, flag2, flag3, flag4, flag5))
        assert_true (flag1 == 1 and flag2 == 1 and flag3 == 1 and flag4 == 1 and flag5 == 1,
                     "Netskope Association Removal Not found in AuditLog")

    def check_no_critical_alarms_generated(self):
        self.step.genStep("Check critical alarm count")
        sum_rest = getGmsRestSession(GmsRestURL.ALAEM_SUMMARY)
        critial_num = sum_rest['numOfCriticalAlarms']
        self.step.genInfo("Num of critical alarms: %s" % critial_num)
        alarm_descr = getGmsRestSession("alarm/gms?view=active")
        self.step.genInfo("Alarm description: %s" % alarm_descr)
        return critial_num

    def verify_netskope_IPSLA_auditlog(self,AuditLog):
        Name1 = 'Change IPSLA rule destination'
        Descr1 = 'Change IPSLA rule destination'

        Descr2 = "Add Ipsla Rules"
        Res2 = "Ipsla rules added"
        Nepk2 = self.nepk1

        Descr3 = "Add Ipsla Rules"
        Res3 = "Ipsla rules added"
        Nepk3 = self.nepk2

        flag1,flag2,flag3 =0,0,0

        for log in AuditLog:
            if Name1 in log['name'] and Descr1 in log['description'] and log['completionStatus'] == True:
                flag1 = 1
            if Descr2 in log['name'] and Res2 in log['result'] and \
                    Nepk2 in log['nepk'] and log['completionStatus'] == True:
                flag2 = 1
            if Descr3 in log['name'] and Res3 in log['result'] and \
                    Nepk3 in log['nepk'] and log['completionStatus'] == True:
                flag3 = 1

        if flag1 == 1 and flag2 == 1 and flag3 == 1 :
            self.step.genInfo("Netskope IPSLA AuditLog found")
        self.step.genInfo("flag1 is %s flag2 is %s flag3 is %s" %
            (flag1, flag2, flag3))
        assert_true (flag1 == 1 and flag2 == 1 and flag3 == 1 ,
                     "Netskope IPSLA AuditLog NOT found")


    def verify_netskope_IPSLA_removal_auditlog(self,AuditLog):
        Name1 = 'Delete Ipsla Rules'
        Nepk1 = self.nepk1
        Res1 = 'Successfully deleted ipsla rules'

        Name2 = 'Delete Ipsla Rules'
        Nepk2 = self.nepk2
        Res2 = 'Successfully deleted ipsla rules'

        flag1, flag2 = 0, 0

        for log in AuditLog:
            if Name1 in log['name'] and Nepk1 in log['nepk'] and \
                    Res1 in log['result'] and log['completionStatus'] == True:
                flag1 = 1
            if Name2 in log['name'] and Nepk2 in log['nepk'] and \
                    Res2 in log['result'] and log['completionStatus'] == True:
                flag2 = 1

        if flag1 == 1 and flag2 == 1:
            self.step.genInfo("Netskope IPSLA Removal AuditLog found")
        self.step.genInfo("flag1 is %s flag2 is %s " %
                          (flag1, flag2))
        assert_true(flag1 == 1 and flag2 == 1,
                    "Netskope IPSLA Removal AuditLog NOT found")

    def verify_interface_label_move_auditlog(self,AuditLog):
        Name1 = 'Netskope interfaces'
        Res1 =  'Updated Netskope interface configuration successfully'

        flag1 = 0

        for log in AuditLog:
            if Name1 in log['name'] and Res1 in log['result'] and log['completionStatus'] == True:
                flag1 = 1

        if flag1 == 1 :
            self.step.genInfo("Netskope Label Movement AuditLog found")
        self.step.genInfo("flag1 is %s" % flag1)
        assert_true(flag1 == 1, "Netskope Label Movement AuditLog NOT found")

    def set_geo_location_for_appliances(self,lat=None,long=None):
        self.step.genInfo("Setting Geo Location For Appliances on GMS")
        if lat == None:
            lat = 37.56425094604492
        if long == None:
            long = -121.63404083251953
        for app in self.sps:
            nepk = self.getApplianceID(app['name'])
            data = {"wx": -1,
                    "wy": -1,
                    "latitude": lat,
                    "longitude": long
                    }
            # For Chennai Lat 13.0843 Long 80.2705
            postGmsRestSession("gms/grNode/forNePk?nePk=%s" % nepk, data)


    def verify_netskope_connection_status(self,nepk,label):
        label_id = self.get_label_id(label_names=[label], int_type='wan')
        key = str(nepk) + "_" + label_id[0]
        exp_dict = {key: 'Up'}
        resp = getGmsRestSession("thirdPartyServices/netskope/connectionStatus?nePk=%s" % nepk)
        flag = 0
        if exp_dict == resp :
            self.step.genInfo("Connection status Up for nepk %s & label %s" % (nepk, label))
        else:
             assert("Connection status not up")

    def netskope_appliance_interface_shut(self,sp,interfaces):
        sp_sess = ApplianceSession(sp)
        for interface in interfaces:
            sp_sess.execute("interface %s shutdown" % interface)

    def netskope_appliance_interface_no_shut(self,sp,interfaces):
        sp_sess = ApplianceSession(sp)
        for interface in interfaces:
            sp_sess.execute("no interface %s shutdown" % interface)

    def netskope_set_appliance_location(self,sp,contact_name="",contact_email="",address="",city="",
                                country="",state="",zipcode=""):
        nepk = self.gmsrest.getAppliancesNepk(sp['name'])
        data = {"overlaySettings":{"ipsecUdpPort":"12000","isUserDefinedIPSecUDPPort":False},
                "contact":{"name":contact_name,"email":contact_email},"location":{
                "address":address, "address2":"","city":city,"country":country,"state":state,
                "zipCode":zipcode}}
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % nepk, data)
