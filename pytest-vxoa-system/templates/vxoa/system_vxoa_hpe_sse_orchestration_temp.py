import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

class SystemHPESSEOrchTemp(SystemVxoaTemp, FlowsHelpers, object):
    """
    This is a template for HPE SSE orchestration testcases.

    author: Nithya Veluswamy
    """
    def init(self):
        #self.step = StepGenerator(self.__class__.__doc__)
        pass

    def setUp(self):
        self.base_init()
        self.sps = ApMgmGlobals.getallAppliance()
        testbedname = os.environ['PYUNIT_TESTBED']
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.tgs = ApMgmGlobals.getTestbed().TGs()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.traffic_src1 = self.tgs[0]['name']
        self.traffic_src2 = self.tgs[1]['name']
        self.flow_src_ip1 = self.tb_params['TGA1-ETH1']
        self.flow_src_ip2 = self.tb_params['TGA2-ETH1']
        self.app_location = self.drive_data["app_location"]
        self.flow_dst_ip1 = self.drive_data["flow_dst_url"][0]
        self.flow_dst_ip2 = self.drive_data["flow_dst_url"][1]
        self.flow_dst_ip3 = self.drive_data["flow_dst_url"][2]
        self.flow_dst_ip4 = self.drive_data["flow_dst_url"][3]
        self.flow_dst_ip5 = self.drive_data["flow_dst_url"][4]
        self.flow_dst_ip6 = self.drive_data["flow_dst_url"][5]

        self.url1 = "https://" + self.drive_data["flow_dst_url"][0]
        self.url2 = "https://" + self.drive_data["flow_dst_url"][1]
        self.url3 = "https://" + self.drive_data["flow_dst_url"][2]
        self.url4 = "https://" + self.drive_data["flow_dst_url"][3]
        self.url5 = "https://" + self.drive_data["flow_dst_url"][4]
        self.url6 = "https://" + self.drive_data["flow_dst_url"][5]
        self.HA_apps = self.drive_data['hpe_sse_HA_appliances']
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.HA_apps[0])
        self.nepk2 = self.gmsrest.getAppliancesNepk(self.HA_apps[1])
        self.hpe_sse_appls = self.drive_data['hpe_sse_appliances']
        self.ports = self.drive_data['ports']
        self.loopback_orch = self.drive_data["loopback_orch"]
        self.loopback_orch_pool = self.loopback_orch[0]
        self.loopback_orch_label = self.loopback_orch[1]
        self.hpe_sse_token_name =  self.drive_data['hpe_sse_token_name'][0]
        self.hpe_sse_token_key = self.drive_data['hpe_sse_token_key'][0]
        self.hpe_sse_domain = self.drive_data['hpe_sse_domain'][0]
        self.hpe_sse_tunnel_id = self.drive_data['hpe_sse_tunnel_id'][0]
        self.hpe_sse_location_suffix = self.drive_data['hpe_sse_location_suffix'][0]
        self.hpe_sse_polling_interval = self.drive_data['hpe_sse_poll_int'][0]
        self.hpe_sse_primary_labels = self.drive_data["hpe_sse_primary_labels"]
        self.hpe_sse_secondary_labels = self.drive_data["hpe_sse_secondary_labels"]
        self.hpe_sse_backup_labels = self.drive_data["hpe_sse_backup_labels"]
        self.hpe_sse_load_balance = self.drive_data["hpe_sse_load_balance"]
        self.delayloss_int = self.drive_data["delay_loss_ints"]
        self.ipsla_src_int = self.drive_data['ipsla_src_int'][0]
        if self.hpe_sse_backup_labels == ['']:
            self.hpe_sse_backup_labels = []

        self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.beyond9114 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0406')))
        self.wanem1_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[1])
        self.wanem2_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[2])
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


    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.tearDown_case()
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def tearDown_case(self):
        pass

    def check_connectivity_hpe_sse(self, expected="UP"):
        self.step.genInfo("Checking HPE SSE connectivity")
        status_dict = {0:'AUTH_FAILED',1:"UP", 2:'UNREACHABLE', 3: "DOWN"}
        output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_CONNECTIVITY)
        status = output['connectivity']
        self.step.genInfo('HPE SSE Connection status is %s ' % status)
        if status_dict[status] == expected:
            return True
        return False

    def check_subscription(self, cloud=None, username=None, partnerkey=None, domain=None):
        subscription_data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBSCRIPTION)
        if cloud == subscription_data["cloud"] and username == subscription_data["username"] and partnerkey == subscription_data["partnerKey"] and domain == subscription_data["domain"]:
            return True
        else:
            return False

    def subscribe_hpe_sse(self, data=None, token_name=None, token_key=None, domain=None,tunnel_id=None,
                          location_suffix=None,polling_interval=600, check_connectivity=True, max_delay=180,
                          interval=10):
        #self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Configuring hpe sse subscription")
        if token_name is None:
            token_name = self.hpe_sse_token_name
        if token_key is None:
            token_key = os.environ['hpesse_subscription_secret_key']
        if tunnel_id is None:
            tunnel_id = self.hpe_sse_tunnel_id
        if location_suffix is None:
            location_suffix = self.hpe_sse_location_suffix
        if domain is None:
            domain = self.hpe_sse_domain
        if data is None:
            data = {
                "apiTokenName":token_name ,
                "apiTokenKey": token_key,
                "apiDomainName":domain ,
                "fqdnDomainName": tunnel_id,
                "orchestratorName": location_suffix
            }
        data1 = {"pollingInterval": polling_interval}
        subscribed = self.check_connectivity_hpe_sse(expected="up")
        #subscribed = self.check_subscription(cloud=cloud, username=username, partnerkey=partnerkey, domain=domain)
        if not subscribed:
            self.step.genInfo("Data Passed to below RestApi: %s " % data)
            postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBSCRIPTION, data)
        else:
            self.step.genInfo("hpe sse subsciption already exists.")
        self.step.genInfo("Data Passed to below RestApi: %s " % data1)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POLLINGINTERVAL, data1)
        if check_connectivity:
            delay = 0
            while delay < max_delay:
                status = self.check_connectivity_hpe_sse()
                if status:
                    self.step.genInfo("hpe sse subsciption successful and connectivity is UP")
                    break
                self.step.genInfo("Waiting for Hpe sse connectivity to be UP...")
                time.sleep(interval)
                delay += interval
            if not status:
                raise Exception("Hpe sse connectivity is down after %s seconds. Hpe sse subsciption Failed" % str(max_delay))
        else:
            self.step.genInfo("Hpe sse subsciption activated.")

    def delete_hpe_sse_subsribtion(self):
        self.step.genStep("Deleting Hpe sse subscription")
        deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBSCRIPTION)
        self.step.genInfo("Hpe sse subscription deleted")

    def create_hpe_sse_bio(self):
        BIOdetail = {"name": "HPESSE_BIO", "topology": {"topologyType": 1}, "match": {"acl": ""},
                     "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                     "wanPorts": {"primary": [], "backup": [], "multiCrossConnect": {}}, "bondingPolicy": 2,
                     "useBackupOnBrownout": False, "trafficClass": "1", "boostTraffic": False,
                     "overlayFallbackOption": 3,
                     "internetPolicy": {"policyList": ["backhaul_via_overlay"], "pathLoad": 1,
                                        "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                        "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                        "excludeBrownoutLinks": False, "bandwidthThreshold": 80},
                     "lanDscp": "trust-lan", "wanDscp": "be", "zoneId": 0}
        self.gmsrest.removeApplyOverlay()
        time.sleep(300)
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(BIOdetail)
        data ={'1': {'0': {'name': 'HPESSE_BIO', 'id': 1,
                         'topology': {'topologyType': 1, 'hubs': [], 'useRegions': False, 'externalHubs': []},
                         'match': {
                             'overlayAcl': '{"data":{"Overlay_HPESSE_BIO":{"entry":{"1000":{"permit":true,'
                                           '"comment":""}}}},"options":{"merge":true,"delDependent":true}}'},
                         'brownoutThresholds': {'loss': 0, 'latency': 0, 'jitter': 0},
                         'wanPorts': {'primary': ['1'], 'backup': [], 'multiCrossConnect': {}, 'secondary': []},
                         'bondingPolicy': 2, 'useBackupOnBrownout': False, 'pathLoading': 3, 'minFecPercentage': 2,
                         'maxFecPercentage': 20, 'disqualifyBehavior': 1, 'linkReorderFrequency': 2, 'minPOCWait': 5,
                         'maxPOCWait': 100, 'fecWaitTime': 80, 'wanLabelMap': {}, 'trafficClass': '1',
                         'tunnelUsagePolicy': {}, 'boostTraffic': False, 'overlayFallbackOption': '3',
                         'lanDscp': 'trust-lan', 'wanDscp': 'be',
                         'internetPolicy': {'policyList': ['sp_axis'], 'pathLoad': 1,
                                            'serviceLevelObjective': 1, 'brownoutLossThreshold': 0,
                                            'brownoutLatencyThreshold': 0, 'brownoutJitterThreshold': 0,
                                            'bandwidthThreshold': 80, 'excludeBrownoutLinks': False}, 'zoneId': 0,
                         'useSecondaryOnBrownout': False}}}
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION,data)
        self.step.genInfo("Overlays created")

    def apply_hpe_sse_bio(self):
        self.step.genStep("Creating Hpe sse overlay and applying it.")
        for i in range(10):
            connected = self.check_connectivity_hpe_sse()
            if not connected:
                self.step.genInfo("Looping.. Hpe sse connectivity is still not up.")
                time.sleep(12)
            else:
                break
        if not connected:
            raise Exception("Hpe sse connectivity is Down. so can't create a BIO with Hpe sse")
        else:
            self.applyBIO(BIO="HPESSE_BIO")
            time.sleep(180) # waiting for config to get pushed
            self.step.genInfo("Hpe sse Overlay applied")

    def pause_hpe_sse_orchestration(self, pause=True):
        data = {"paused": pause}
        self.step.genStep("Pausing/Unpausing Hpe sse orchestration")
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_hpe_sse_PAUSEORCHESTRATION, data)
        self.step.genInfo("Hpe sse orchestration Paused/Unpaused")

    def configure_hpe_sse_interfaces(self, primary_labels=[], secondary_labels=[], backup_labels=[],
                        primary_int_type="wan", backup_int_type="wan",secondary_int_type='wan'):
        self.step.genStep("Configuring Hpe sse interfaces")
        assert len(primary_labels) > 0, "primary_ints can't be None"
        primary_label_ids = self.get_label_id(label_names=primary_labels, int_type=primary_int_type)
        if backup_labels and backup_labels != ['']:
            backup_label_ids = self.get_label_id(label_names=backup_labels, int_type=backup_int_type)
        else:
            backup_label_ids = []

        if secondary_labels and secondary_labels != ['']:
            secondary_label_ids = self.get_label_id(label_names=secondary_labels, int_type=secondary_int_type)
        else:
            secondary_label_ids = []
        data = {
                "ids": [
                        primary_label_ids,
                        backup_label_ids,
                        secondary_label_ids
                       ]
        }
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_INTERFACES, data)

    def configure_hpe_sse_tunnel_settings(self,exchange_mode="aggressive",tunnel_settings=None):
        self.step.genStep("Configuring Hpe sse tunnel settings")

        if tunnel_settings == None:
            data = {
                "mode":"ipsec",
                "ipSecSuiteB":"none",
                "autoMaxBandwidthEnabled": False,
                "authenticationAlgorithm":"sha256",
                "encryptionAlgorithm":"aes256",
                "ipsecAntiReplayWindow":"disable",
                "lifetime":120,
                "lifebytes":0,
                "pfs":  True,
                "pfsgroup":"14",
                "ikeAuthenticationAlgorithm":"sha256",
                "ikeEncryptionAlgorithm":"aes256",
                "dhgroup":"14",
                "ikeLifetime":480,
                "dpdDelay":10,
                "dpdRetry":3,
                "idType":"address",
                "idStr":"",
                "exchangeMode":exchange_mode,
                "ikeVersion":"2",
                "ikePrf":"auto"
            }
        else:
            data = tunnel_settings
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_TUNNEL_SETTINGS, data)
        time.sleep(120) # waiting for config to get pushed
        self.step.genInfo("Hpe sse tunnel settings configured")

    def create_loopback_orch(self, data=None, vrf_id="0", loopbackpool=None, label=None, zone_id=0,remove_all=False):
        #self.step = StepGenerator(self.__class__.__doc__)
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
                            'ipv4':{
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
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, data)
        time.sleep(120) # waiting for config to get pushed
        self.step.genStep("Loopback orchestration configured/removed")

    def enable_hpe_sse_ipsla(self, enable=True):
        if enable:
            self.step.genInfo("Enabling Hpe sse orchestration IPSLA")
        else:
            self.step.genInfo("Disabling Hpe sse orchestration IPSLA")
        data = {'enableIpslaRuleOrchestration': enable}
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_IPSLASETTING, data)

    def configure_hpe_sse_ipsla(self, data=None, destination=None, mon_type="http-monitor",
                                source_int="Loopback_Orch", interval=30, keepalive_interval=5,
                                sampling_window=30, http_timeout=1, loss_up=0, loss_down=0,
                                latency_up=0, latency_down=0, thresold_up=2, thresold_down=3,
                                metric="metric-or" ):
        self.step.genStep("Configuring Hpe sse orchestration IPSLA")
        if data is None:
            if mon_type == "http-monitor":
                if destination is None:
                    destination = lab_credentials.get('ipsla_host') + ("," + lab_credentials.get('ip_0385'))
                    self.step.genInfo("Enabling http IPSLA for %s" % destination)
                data = {
                        "destination": destination,
                        "downLatency": latency_down,
                        "downLoss": loss_down,
                        "downThreshold": thresold_down,
                        "enableIpslaRuleOrchestration": True,
                        "httpTimeout": http_timeout,
                        "interval": interval,
                        "keepAliveInterval": keepalive_interval,
                        "metricCombination": metric,
                        "samplingWindow": sampling_window,
                        "sourceInterface": source_int,
                        "type": "http-monitor",
                        "upLatency": latency_up,
                        "upLoss": loss_up,
                        "upThreshold": thresold_up}
            elif mon_type == "ip-monitor":
                if destination is None:
                    destination = lab_credentials.get('ipsla_host')
                    self.step.genInfo("Configuring ping IPSLA for %s" % destination)
                data = {
                        "destination": destination,
                        "downLatency": latency_down,
                        "downLoss": loss_down,
                        "downThreshold": thresold_down,
                        "enableIpslaRuleOrchestration": True,
                        "interval": interval,
                        "keepAliveInterval": keepalive_interval,
                        "metricCombination": metric,
                        "samplingWindow": sampling_window,
                        "sourceInterface": source_int,
                        "type": "ip-monitor",
                        "upLatency": latency_up,
                        "upLoss": loss_up,
                        "upThreshold": thresold_up}
        self.enable_hpe_sse_ipsla()
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_IPSLARULE, data)
        time.sleep(120)
        self.step.genInfo("Configured Hpe sse orchestration IPSLA")

    def check_ipsla_state(self, sp=None, dest_tunnel=None, expected_status="Up", loop=15, interval=30):
        self.step.genStep("Verifying IPSLA status for HPE SSE tunnels in %s" % sp['name'])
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
        self.step.genInfo("IPSLA status for Hpe sse tunnels verified in %s. All are in %s state" % (sp['name'], expected_status))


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
        return success


    def associate_appliance_to_hpe_sse(self,appliance_name_list=None,remove_all=False):
        nepk_list = []
        if remove_all == False:
            if appliance_name_list is None:
                appliance_name_list = self.hpe_sse_appls
            for appl_name in appliance_name_list:
                nepk = self.gmsrest.getAppliancesNepk(appl_name)
                nepk_list.append(str(nepk))
                self.step.genInfo("nepk_list is %s" % nepk_list)
        list1 = []
        for nepk in nepk_list:
            a = {'nePk':nepk,'priority':0,'lastUpdateTime':0}
            list1.append(a)
        data = {'enabled':list1}
        self.step.genInfo(data)
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        ret = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_ASSOCIATION, data)
        self.step.genInfo(ret)
        time.sleep(120)
        self.step.genInfo("Appliance Succesfully associated with/removed from Hpe sse")


    def get_discovered_endpoints_to_hpe_sse(self,app_name=None,label=None):
        app_id = self.getApplianceID(app_name)
        data = [app_id]
        output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_LOCATION,data)
        label_id = self.get_label_id(label_names=[label], int_type='wan')
        for item in output:
            if item['labelId'] == label_id[0]:
                return item['popIps']
            else:
                self.step.genWarning("Invalid Label")

    def configure_hpe_sse_pop_override(self,app_name_list,label_list,primary_fqdn,sec_fqdn):
        for app_name in app_name_list:
            nepk = self.getApplianceID(app_name)
            for label in label_list:
                label_id = self.get_label_id(label_names=[label], int_type='wan')
                data = {"pop1":primary_fqdn,"pop2":sec_fqdn}
                self.step.genInfo("Data Passed to below RestApi: %s " % data)
                postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POPOVERRIDE_SET %
                               (nepk,label_id[0]),data)

    def delete_hpe_sse_pop_override(self,app_name,label):
        nepk = self.getApplianceID(app_name)
        label_id = self.get_label_id(label_names=[label], int_type='wan')

        deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POPOVERRIDE_SET % (nepk,label_id[
            0]))

    def get_hpe_sse_pop_override(self,app_name=None,label=None):
        popOv = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_POPOVERRIDE_GET)
        if app_name != None:
            nepk = self.getApplianceID(app_name)
            label_id = self.get_label_id(label_names=[label], int_type='wan')
            return popOv[nepk][label_id[0]]
        else:
            return popOv

    def verify_location_name(self,cluster_name,app_name):
        nepk = self.getApplianceID(app_name)
        data = [nepk]
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        locations = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_LOCATION, data)
        for loc in locations:
            loc_name = loc['locationName']
            loc_name = loc_name.split("_")[0]
            self.step.genStep("Expected Cluster_name : %s ; Actual Cluster Name in Location:%s" % (
                cluster_name,loc_name))
            assert_true(cluster_name == loc_name)

    def configure_sublocation(self,app_name_list,label_name_list=None,network_list=None,
                              remove_all=False):
        data_remove_all=[]
        if remove_all == True:
            self.step.genInfo("Data Passed to below RestApi: %s " % data_remove_all)
            postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBLOCATION, data_remove_all)
        else:
            nepk_list = []
            label_id_list = []
            for app_name in app_name_list:
                nepk =  self.getApplianceID(app_name)
                nepk_list.append(nepk)
            for label_name in label_name_list:
                label_id = self.get_label_id(label_names=[label_name], int_type='lan')
                label_id_list.append(int(label_id[0]))

            data = [{"id":-1,"name":"","appliance":{"nePk":nepk_list,"group":[],"region":[],
                                                    "all": 'False'}, "applianceStr":app_name_list[0],
                     "subLocationName": "sub1", "subLocation": {"lanSubnet": [], "lanLabel":
                    [label_id_list[0]],"lanZone": [], "addressGroup": []},
                     "subLocationStr": ""}]
            self.step.genInfo("Data Passed to below RestApi: %s " % data)
            postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_SUBLOCATION, data)

    def verify_sublocations_created(self,app_name,sl_name):
        nepk = self.getApplianceID(app_name)
        data = [nepk]
        self.step.genInfo("Data Passed to below RestApi: %s " % data)
        locations = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_LOCATION,data)
        for location in locations:
            if location['appliance'] == app_name:
                self.step.genInfo("Expected sl_name : %s" % sl_name)
                act_sl = location['sublocations'][0]['sublocationName']
                self.step.genInfo("Actual Sl_name : %s" % act_sl)
                assert_true(act_sl == sl_name,"Sublocation Not created")
                self.step.genStep("Sublocation Created. Sublocation Name Verified")
            else:
                assert_false("Mention correct Appliance Name")

    def change_cluster_name(self,app_name_list,cluster_name):
        for app_name in app_name_list:
            nepk = self.getApplianceID(app_name)
            data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_CLUSTERNAME % nepk)
            data['site'] = cluster_name
            self.step.genInfo("Data Passed to below RestApi: %s " % data)
            postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_HPE_SSE_CLUSTERNAME % nepk,data)

















