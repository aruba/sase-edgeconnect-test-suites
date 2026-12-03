import lab_credentials
import logging
import random
import re

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

class SystemZscalerOrchTemp(SystemVxoaTemp, FlowsHelpers, object):
    """
    This is a template for zscaler orchestration testcases.
    author: srath
    """
    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.sps = ApMgmGlobals.getallAppliance()
        testbedname = os.environ['PYUNIT_TESTBED']
        self.sp1 = self.sps[0]
        if testbedname == "SQA4_AUTO_Zscaler":
            self.sp2 = self.sps[2]
        elif testbedname == "sqa5-zscaler":
            self.sp2 = self.sps[1]
        try:
            self.traffic_src1 = self.drive_data['traffic_src'][0]
            self.traffic_src2 = self.drive_data['traffic_src'][1]
            self.traffic_src3 = self.drive_data['traffic_src'][2]
            self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
            self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
            self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
            self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
            self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
            self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
            self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
            self.flow_dst_ip5 = self.drive_data['flow_dst_ip'][4]
            self.flow_dst_ip6 = self.drive_data['flow_dst_ip'][5]
            self.app_location = self.drive_data["app_location"]
            self.url1 = "https://" + self.flow_dst_ip1
            self.url2 = "https://" + self.flow_dst_ip2
            self.url3 = "https://" + self.flow_dst_ip3
            self.url4 = "https://" + self.flow_dst_ip4
            self.url5 = "https://" + self.flow_dst_ip5
            self.url6 = "https://" + self.flow_dst_ip6
            self.HA_apps = self.drive_data['HA_appliances']
            self.nepk1 = self.gmsrest.getAppliancesNepk(self.HA_apps[0])
            self.nepk2 = self.gmsrest.getAppliancesNepk(self.HA_apps[1])
            self.zs_appls = self.drive_data['zscaler_appliances']
            self.ports = self.drive_data['ports']
            self.loopback_orch = self.drive_data["loopback_orch"]
            self.loopback_orch_pool = self.loopback_orch[0]
            self.loopback_orch_label = self.loopback_orch[1]
            self.zscaler_subscription = self.drive_data["zscaler_subscription"]
            self.zscaler_cloud =  self.zscaler_subscription[0]
            self.zscaler_username = self.zscaler_subscription[1]
            self.zscaler_password = self.zscaler_subscription[2]
            self.zscaler_partnerkey = self.zscaler_subscription[3]
            self.zscaler_domain = self.zscaler_subscription[4]
            self.zscaler_polling_interval = self.zscaler_subscription[5]
            self.zscaler_primary_labels = self.drive_data["zscaler_primary_labels"]
            self.zscaler_backup_labels = self.drive_data["zscaler_backup_labels"]
            if self.zscaler_backup_labels == ['']:
                self.zscaler_backup_labels = []
            self.location_subnets = self.drive_data["location_subnets"]
            self.tgs_name = [self.traffic_src1, self.traffic_src2]
            if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
            self.all_src_sess = []
            self.all_dst_sess = []
            self.src_sess1 = self.tgs[0]['tgsess']
            self.all_src_sess.append(self.src_sess1)
            self.src_sess2 = self.tgs[1]['tgsess']
            self.all_src_sess.append(self.src_sess2)
            self.src_ip=None
            self.dst_ip=None
            self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
            self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
            self.beyond9114 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0406')))
            self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
            self.gms_beyond960 = compareGMSVersion('9.6.0')

            self.wanem_session = session.Wan_Emulator(ApMgmGlobals.getTestbed().WEs()[0])
            self.delayloss_int = self.drive_data["delay_loss_ints"]
            self.sl_name = self.drive_data["sub_location"]
            self.sl_subnets = self.drive_data["sub_location_subnets"]
            self.sl_subnet1 = self.drive_data['subnet1'][0]
            self.sl_subnet2 = self.drive_data['subnet2'][0]
            self.sl_subnet3 = self.drive_data['subnet3'][0]
            self.sl_subnet4 = self.drive_data['subnet4'][0]
            self.sl_subnet5 = self.drive_data['subnet5'][0]
            self.init()  # Testcase specific init will override this
            #2410 E CamelBack Rd,Phoenix,Arizona,85016,US


        except:
            pass
        self.gateway_options = None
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
            #self.abortTraffic()
            self.resetFlows()
            self.tearDown_case()
            for src_sess in self.all_src_sess:
                src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def tearDown_case(self):
        pass

    def check_connectivity(self, expected="up"):
        self.step.genInfo("Checking zscaler connectivity")
        status_dict = {1: "up", 0: "down"}
        output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONNECTIVITY)
        status = output['connectivity']
        if status_dict[status] == expected:
            return True
        return False

    def check_subscription(self, cloud=None, username=None, partnerkey=None, domain=None):
        subscription_data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION)
        if cloud == subscription_data["cloud"] and username == subscription_data["username"] and partnerkey == subscription_data["partnerKey"] and domain == subscription_data["domain"]:
            return True
        else:
            return False

    def subscribe_zscaler(self, data=None, cloud=None, username=None, password=None, partnerkey=None, domain=None, polling_interval=600, check_connectivity=True, max_delay=180, interval=10):
        self.step.genStep("Configuring Zscaler subscription")
        if cloud is None:
            cloud = self.zscaler_cloud
        if username is None:
            username = self.zscaler_username
        if password is None:
            password = self.zscaler_password
        if partnerkey is None:
            partnerkey = self.zscaler_partnerkey
        if domain is None:
            domain = self.zscaler_domain
        if data is None:
            data = {
            "cloud": cloud,
            "username": username,
            "password": password,
            "partnerKey": partnerkey,
            "domain": domain
        }
        data1 = {"pollingInterval": polling_interval}
        subscribed = self.check_connectivity(expected="up")
        #subscribed = self.check_subscription(cloud=cloud, username=username, partnerkey=partnerkey, domain=domain)
        if not subscribed:
            postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION, data)
        else:
            self.step.genInfo("Zscaler subsciption already exists.")
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_POLLINGINTERVAL, data1)
        if check_connectivity:
            delay = 0
            while delay < max_delay:
                status = self.check_connectivity()
                if status:
                    self.step.genInfo("Zscaler subsciption successful and connectivity is UP")
                    break
                self.step.genInfo("Waiting for Zscaler connectivity to be UP...")
                time.sleep(interval)
                delay += interval
            if not status:
                raise Exception("Zscaler connectivity is down after %s seconds. Zscaler subsciption Failed" % str(max_delay))
        else:
            self.step.genInfo("Zscaler subsciption activated.")

    def delete_zscaler_subsribtion(self):
        self.step.genStep("Deleting Zscaler subscription")
        timeout = 300
        timer = 0
        while (True):
            try:
                deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_SUBSCRIPTION)
                self.step.genInfo("Zscaler subscription deleted")
                break
            except:
                if timer >= timeout:
                    logging.info("Failed to delete Zscaler Subscription")
                    break
                logging.info("Waiting for 60 seconds before trying to delete again")
                time.sleep(60)
                timer += 60

    def create_zscaler_bio(self,BIOdetail=None):
        if not BIOdetail:
            BIOdetail = {'name': "ZscalerBIO",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["sp_zscaler"],
                                        "localBreakout": None},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_ZscalerBIO\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.removeApplyOverlay()
        time.sleep(300)
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def apply_zscaler_bio(self):
        self.step.genStep("Creating Zscaler overlay and applying it.")
        for i in range(10):
            connected = self.check_connectivity()
            if not connected:
                self.step.genInfo("Looping.. zscaler connectivity is still not up.")
                time.sleep(12)
            else:
                break
        if not connected:
            raise Exception("Zscaler connectivity is Down. so can't create a BIO with zscaler")
        else:
            self.applyBIO(BIO="ZscalerBIO")
            time.sleep(180) # waiting for config to get pushed
            self.step.genInfo("Zscaler Overlay applied")

    def pause_zscaler_orchestration(self, pause=True):
        data = {"paused": pause}
        self.step.genStep("Pausing/Unpausing Zscaler orchestration")
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_PAUSEORCHESTRATION, data)
        self.step.genInfo("Zscaler orchestration Paused/Unpaused")

    def configure_zscaler(self, primary_labels=[], secondary_labels=[], backup_labels=[],
                          ike_version=1, exchange_mode="aggressive", tunnel_setting=None,
                          primary_int_type="wan", backup_int_type="wan", secondary_int_type="wan"):
        self.step.genStep("Configuring Zscaler interfaces and tunnel settings")
        assert len(primary_labels) > 0, "primary_labels can't be None"
        primary_label_ids = self.get_label_id(label_names=primary_labels, int_type=primary_int_type)
        if secondary_labels and secondary_labels != ['']:
            secondary_label_ids = self.get_label_id(label_names=secondary_labels,
                                                    int_type=secondary_int_type)
        else:
            secondary_label_ids = []
        if backup_labels and backup_labels != ['']:
            backup_label_ids = self.get_label_id(label_names=backup_labels,
                                                 int_type=backup_int_type)
        else:
            backup_label_ids = []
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
                    "presharedKey": "",
                    "ikeAuthenticationAlgorithm": "sha1",
                    "ikeEncryptionAlgorithm": "aes128",
                    "dhgroup": "2",
                    "ikeLifetime": 1440,
                    "dpdDelay": 10,
                    "dpdRetry": 3,
                    "idType": "ufqdn",
                    "idStr": "",
                    "exchangeMode": exchange_mode,
                    "ikeVersion": ike_version,
                    "authenticationAlgorithm": "sha1",
                    "encryptionAlgorithm": "null",
                    "ipsecAntiReplayWindow": "1024",
                    "lifebytes": 0,
                    "lifetime": 480,
                    "pfs": False,
                    "pfsgroup": "14"
                },
                "locationSetting": {
                    "authRequired": False,
                    "sslScanEnabled": False,
                    "xffForwardEnabled": False,
                    "ofwEnabled": False
                }
            }
        else:
            data = {
                "interfaces": [
                    primary_label_ids,
                    backup_label_ids
                ],
                "tunnelSetting": tunnel_setting,
                "locationSetting": {
                    "authRequired": False,
                    "sslScanEnabled": False,
                    "xffForwardEnabled": False,
                    "ofwEnabled": False
                }
            }
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONFIGURATION, data)
        time.sleep(120)  # waiting for config to get pushed
        self.step.genInfo("Zscaler interfaces and tunnel settings configured")

    def validate_sublocation1(self, sl_name=None, wan_label='INET1',app_name=None,
                              subnets =None, exist='yes'):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        for app in appliances:
            if app["hostName"] == app_name:
                app_id = app['id']

        found = 0
        sublocation_config = getGmsRestSession(
            "thirdPartyServices/zscaler/gatewayOptionsAppliance" + "?nePk=" + app_id)

        for sublocation_config_item in sublocation_config:
            try:
                self.step.genInfo(sublocation_config_item['subLocation'])
                r = re.search(sl_name[0], sublocation_config_item['subLocation'])
                if r != None:
                    a = str(sl_name[0])+'_'+str(app_name)
                    self.Subnets[a] =  sublocation_config_item['ipAddresses']
                    self.step.genInfo('Subnets in Sublocation %s on appliance %s is %s' % (sl_name,app_name,subnets))
                    self.step.genInfo("Sublocation %s created on appliance %s" % (sl_name,app_name))
                    found = 1
                    wanl =  sublocation_config_item['location']
            except:
                pass

        self.step.genInfo('Subnets are %s' % self.Subnets)
        a = str(sl_name[0]) + '_' + str(app_name)
        if exist == "Yes":
            self.step.genStep("Validating if sub locations are PRESENT IN zscaler")
            if found == 0:
                assert_true(False,"Sublocation %s Not Created on appliance %s. This is Not Expected" % (sl_name,app_name))
            else:
                if wanl == wan_label:
                    self.step.genStep("Sub locations %s is CREATED/ PRESENT IN zscaler appliance %s with WAN label %s"
                                      % (sl_name,app_name,wanl))
                else:
                    assert_true(False,"Sub locations %s is CREATED/ PRESENT IN zscaler appliance %s  "
                            " But Wan Label does not match, Expected %s Actual %s" % (sl_name,app_name,wan_label,wanl))
                if subnets == self.Subnets[a]:
                    self.step.genInfo("Subnet is as Expected")
                else:
                    assert_true(False,"Subnets for the Sublocation is not as expected, "
                                 "Expected : %s ; Actual : %s" %(subnets,self.Subnets[a]))
        else:
            self.step.genStep("Validating if sub locations are NOT PRESENT IN zscaler")
            if found == 1:
                if subnets != None:
                    if subnets != self.Subnets[a]:
                        self.step.genInfo("Sublocation with this Subnet NOT Created as Expected")
                else:
                    assert_true(False,"Sublocation %s with Subnet %s is created  on appliance %s. This is not Expected" % (sl_name,subnets,app_name))
            else:
                self.step.genStep("Sub location %s  NOT  PRESENT IN zscaler appliance %s as Expected" % (sl_name,app_name))







    # def validate_sublocation(self, sl_name=None, app_name=None, gatewayOptions= None, **kwargs):
    #     if kwargs.get('Negative') == "yes":
    #         self.step.genStep("validating sub locations for zscaler")
    #         appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
    #         app_ids = [app['id'] for app in appliances]
    #         logging.info(app_ids)
    #         for app_id in app_ids:
    #             sublocation_config = getGmsRestSession(
    #                 GmsRestURL.THIRDPARTYSERVICES_ZSCALER_GATEWAYOPTIONSAPPLIANCE + "?nePk=" + app_id)
    #             for sub_conf in sublocation_config:
    #                 if "subLocation" in sub_conf.keys():
    #                     logging.info(sub_conf['subLocation'])
    #                     try:
    #                         for i in sub_conf['subLocation']:
    #                             assert i != sl_name
    #                             return True
    #                     except AssertionError as msg:
    #                         print('Error : Sublocation name is not available.')
    #                     # assert sub_conf['subLocation'] == sl_name
    #                 if "appliance" in sub_conf.keys():
    #                     logging.info(sub_conf['appliance'])
    #                     try:
    #                         for i in sub_conf['appliance']:
    #                             assert i != app_name
    #                             return True
    #                     except AssertionError as msg:
    #                         print('Error : Appliance name is not available.')
    #                     # assert sub_conf['appliance'] == app_name
    #             logging.info(sublocation_config)
    #     else:
    #         self.step.genStep("validating sub locations for zscaler")
    #         appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
    #         app_ids = [app['id'] for app in appliances]
    #         logging.info(app_ids)
    #         for app_id in app_ids:
    #             sublocation_config = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_GATEWAYOPTIONSAPPLIANCE+"?nePk="+app_id)
    #             for sub_conf in sublocation_config:
    #                 if "subLocation" in sub_conf.keys():
    #                     logging.info(sub_conf['subLocation'])
    #                     try:
    #                         for i in sub_conf['subLocation']:
    #                             assert i == sl_name
    #                             return True
    #                     except AssertionError as msg:
    #                         print('Error : Sublocation name is not available.')
    #                     #assert sub_conf['subLocation'] == sl_name
    #                 if "appliance" in sub_conf.keys():
    #                     logging.info(sub_conf['appliance'])
    #                     try:
    #                         for i in sub_conf['appliance']:
    #                             assert i == app_name
    #                             return True
    #                     except AssertionError as msg:
    #                         print('Error : Appliance name is not available.')
    #                     #assert sub_conf['appliance'] == app_name
    #                 if "gatewayOptions" in sub_conf.keys():
    #                     logging.info(sub_conf['gatewayOptions'])
    #                     try:
    #                         for i in sub_conf['gatewayOptions']:
    #                             assert i == gatewayOptions
    #                             return True
    #                     except AssertionError as msg:
    #                         print('Error : gatewayOptions name is not available.')
    #             logging.info(sublocation_config)

    #
    def enable_zscaler_gateway_orchestration(self, enable=True):
        self.step.genInfo(" Enabling/Disabling Zscaler gateway orchestration")
        data = {"orchestrate": enable}
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ORCHESTRATEGATEWAYOPTIONS, data)
        time.sleep(120) # waiting for config to get push
        self.step.genInfo("Zscaler gateway orchestration enabled/disabled")


    def configure_sublocation(self, data=None, rule_names_list=[], sub_loc_names_list=[], appliances_list=[], regions_list=[],
                               groups_list=[], wan_labels_list=[], lan_labels_list=[], lan_subnets_list=[], lan_zones_list=[], app_loc=True,
                               region_loc=False, group_loc=False, all_app=False, all_loc=False, gateway_options=None, **kwargs):
        self.step.genStep("configuring sub locations for zscaler")
        self.enable_zscaler_gateway_orchestration()
        data_list = []
        lan_subnets=[]

        for item_position,rule_name in enumerate(rule_names_list):
            self.step.genInfo("item_position is %s" % item_position)
            sub_loc_name = sub_loc_names_list[item_position]
            groups=[]
            regions=[]
            if lan_subnets_list:
                lan_subnets =lan_subnets_list[item_position]
            lan_zone_ids =[]
            if groups_list:
                groups = groups_list(item_position)
            if regions_list:
                regions = regions_list[item_position]
            if lan_subnets_list :
                lan_subnets = lan_subnets_list[item_position]
            if lan_zones_list :
                lan_zones = lan_zones_list[item_position]
                lan_zone_ids =[]
                for zone in lan_zones:
                    lan_zone_ids.append(int(self.get_zone_id_from_sp(self.sps[0], zone_name=zone)))

            appliances = appliances_list[item_position]
            # app_ids = []
            # for app in appliances:
            #     app_ids.append(get_app_id(app))
            wan_labels=wan_labels_list[item_position]
            wan_label_ids = []
            for label in wan_labels:
                wan_label_ids.append(int(self.get_label_id([label], 'wan')[0]))

            lan_label_ids = []
            if lan_labels_list:
                lan_labels = lan_labels_list[item_position]
                for label in lan_labels:
                    lan_label_ids.append(int(self.get_label_id([label],'lan')[0]))


            if gateway_options is None:
                gateway_options = {
                    "xffForwardEnabled": False,
                    "authRequired": False,
                    "cautionEnabled": False,
                    "aupEnabled": False,
                    "sslScanEnabled": False,
                    "zappSslScanEnabled": False,
                    "aupBlockInternetUntilAccepted": False,
                    "aupForceSslInspection": False,
                    "aupTimeoutInDays": 0,
                    "kerberosAuth": False,
                    "surrogateIP": False,
                    "idleTimeInMinutes": 0,
                    "displayTimeUnit": "HOUR",
                    "surrogateIPEnforcedForKnownBrowsers": False,
                    "surrogateRefreshTimeInMinutes": 0,
                    "surrogateRefreshTimeUnit": "HOUR",
                    "ofwEnabled": False,
                    "ipsControl": False
                }
            app_nepk_list = []
            for app in appliances:
                app_nepk_list.append(self.getApplianceID(app))

            data ={
                "id": item_position+1,
                "name": rule_name,
                "appliance": {
                    "region": regions,
                    "group": groups,
                    "nePk": app_nepk_list,
                    "all": all_app
                },
                "location": {
                    "wanLabel": wan_label_ids,
                    "all": all_loc
                },
                'applianceStr': self.zs_appls[0],
                'locationStr':self.zscaler_primary_labels[0],
                "subLocationName": sub_loc_name,
                'sublocationStr': str(lan_subnets),
                "subLocation": {
                    "lanSubnet": lan_subnets,
                    "lanLabel": lan_label_ids,
                    "lanZone": lan_zone_ids
                },
                "gatewayOptions": gateway_options,
                'gatewayOptionsStr': str(gateway_options),
                "bandwidthControl": {
                    "upBandwidth": 0,
                    "dnBandwidth": 0,
                    "bwControl": "userPercent"
                }
            }

            data_list.append(data)

        self.step.genInfo('DataList is %s' % data_list)

        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_LOCATIONCONFIG, data_list)
        time.sleep(120)  # waiting for config to get pushed
        self.step.genInfo("sub locations for zscaler configured")

    def remove_sub_location(self):
        self.step.genStep("Removing sub locations for zscaler")
        data = []
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_LOCATIONCONFIG, data)
        time.sleep(120) # waiting for config to get pushed
        self.enable_zscaler_gateway_orchestration(enable=False)
        self.step.genInfo("sub locations for zscaler removed")

    def configure_sub_location(self, data=None, rule_name="auto1", sub_loc_name="sub1", appliances=[], regions=[],
                               groups=[], wan_labels=[], lan_labels=[], lan_subnets=[], lan_zones=[], app_loc=True,
                               region_loc=False, group_loc=False, all_app=False, all_loc=False, gateway_options=None):
        self.step.genStep("configuring sub locations for zscaler")
        self.enable_zscaler_gateway_orchestration()
        app_ids = []
        temp_lan_zone_ids = []
        for app in appliances:
            app_ids.append(self.getApplianceID(app))

        if wan_labels:
            temp_wan_label_ids = self.get_label_id(label_names=wan_labels, int_type="wan")
            wan_label_ids = [int(x) for x in temp_wan_label_ids]
        else:
            wan_label_ids = wan_labels
        if lan_labels:
            temp_lan_label_ids = self.get_label_id(label_names=lan_labels, int_type="lan")
            lan_label_ids = [int(x) for x in temp_lan_label_ids]
        else:
            lan_label_ids = lan_labels
        if lan_zones:
            zones = self.get_zones()
            for lan_zone in lan_zones:
                for zone_id, zone_data in zones.items():
                    if zone_data['name'] == lan_zone:
                        temp_lan_zone_ids.append(zone_id)
            lan_zone_ids = [int(x) for x in temp_lan_zone_ids]
        else:
            lan_zone_ids = lan_zones
        if app_loc:
            assert len(appliances) > 0, "please provide appliances for location"
        if region_loc:
            assert len(regions) > 0, "please provide regions for location"
        if group_loc:
            assert len(groups) > 0, "please provide groups for location"
        if gateway_options is None:
            gateway_options = {
                "xffForwardEnabled": False,
                "authRequired": False,
                "cautionEnabled": False,
                "aupEnabled": False,
                "sslScanEnabled": False,
                "zappSslScanEnabled": False,
                "aupBlockInternetUntilAccepted": False,
                "aupForceSslInspection": False,
                "aupTimeoutInDays": 0,
                "kerberosAuth": False,
                "surrogateIP": False,
                "idleTimeInMinutes": 0,
                "displayTimeUnit": "HOUR",
                "surrogateIPEnforcedForKnownBrowsers": False,
                "surrogateRefreshTimeInMinutes": 0,
                "surrogateRefreshTimeUnit": "HOUR",
                "ofwEnabled": False,
                "ipsControl": False
            }
        if data is None:
            if self.beyond9200:
                data = [
                    {
                        "id": 1,
                        "name": rule_name,
                        "appliance": {
                            "region": regions,
                            "group": groups,
                            "nePk": app_ids,
                            "all": all_app
                        },
                        'applianceStr': self.zs_appls[0],
                        "location": {
                            "wanLabel": wan_label_ids,
                            "all": all_loc
                        },
                        'locationStr': self.zscaler_primary_labels[0],
                        "subLocationName": sub_loc_name,
                        'sublocationStr': str(lan_subnets),
                        "subLocation": {
                            "lanSubnet": lan_subnets,
                            "lanLabel": lan_label_ids,
                            "lanZone": lan_zone_ids
                        },
                        "gatewayOptions": gateway_options,
                        'gatewayOptionsStr': str(gateway_options),
                        "bandwidthControl": {
                            "upBandwidth": 0,
                            "dnBandwidth": 0,
                            "bwControl": 'userPercent'
                        },
                        "bandwidthControlStr": "Upload=0%,\nDownload=0%"
                    }
                ]

            else:
                data = [
                    {
                        "id": 1,
                        "name": rule_name,
                        "appliance": {
                            "region": regions,
                            "group": groups,
                            "nePk": app_ids,
                            "all": all_app
                        },
                        "location": {
                            "wanLabel": wan_label_ids,
                            "all": all_loc
                        },
                        "subLocationName": sub_loc_name,
                        "subLocation": {
                            "lanSubnet": lan_subnets,
                            "lanLabel": lan_label_ids,
                            "lanZone": lan_zone_ids
                        },
                        "gatewayOptions": gateway_options,
                        "bandwidthControl": {
                            "upBandwidth": 0,
                            "dnBandwidth": 0,
                            "bwControl": 'userPercent'
                        }
                    }
                ]
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_LOCATIONCONFIG, data)
        time.sleep(120)  # waiting for config to get pushed
        self.step.genInfo("sub locations for zscaler configured")


    def removeAllInterfaceLabels(self, data=None):
        zscaler_config = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONFIGURATION)
        logging.info(zscaler_config)

        if data == None:
            data = {"interfaces":[[],[]]}
            zscaler_config.update(data)
        else:
            zscaler_config = data

        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_CONFIGURATION, zscaler_config)


    def configure_zen_override(self, appliance_name=None, label=None, zen1_ip=None, zen2_ip=None, int_type="wan"):
        self.step.genStep("Applying Zen override configuration")
        app_id= self.getApplianceID(appliance_name)
        label_ids = self.get_label_id(label_names=[label], int_type=int_type)
        label_id = label_ids[0]
        data = {"ip1": zen1_ip, "ip2": zen2_ip}
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_REMOTEENDPOINTEXCEPTION % (app_id, label_id), data)
        time.sleep(120) # waiting for config to get pushed
        self.step.genInfo("Zen override configuration applied.")

    def delete_zen_override(self, appliance_name=None, label=None, int_type="wan"):
        self.step.genStep("Deleting Zen override configuration")
        app_id = self.getApplianceID(appliance_name)
        label_ids = self.get_label_id(label_names=[label], int_type=int_type)
        label_id = label_ids[0]
        deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_REMOTEENDPOINTEXCEPTION % (app_id, label_id))
        self.step.genInfo("Zen override configuration deleted.")

    def get_zscaler_gateway_options(self):
        self.step.genStep("Fetching gateway details for appliances")
        app_int={}
        gateways = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_GATEWAYOPTIONSAPPLIANCE)
        for gateway in gateways:
            app_int[gateway['appliance']] = gateway['location']
        self.step.genInfo("Gateway details for appliances fetched")
        return app_int

    def validate_gateway_options(self, gateway_options=None):
        if not isinstance(gateway_options, dict):
            return False, "Gateway options should be a dictionary."

        # Define a set of allowed fields and their corresponding validation criteria
        validation_criteria = {
            "xffForwardEnabled": bool,
            "authRequired": bool,
            "ofwEnabled": bool,
            "ipsControl": bool,
            "cautionEnabled": bool,
            "aupEnabled": bool,
            "sslScanEnabled": bool,
            "zappSslScanEnabled": bool,
            "aupBlockInternetUntilAccepted": bool,
            "aupForceSslInspection": bool,
            "aupTimeoutInDays": int,
            "idleTimeInMinutes": int,
            "surrogateRefreshTimeInMinutes": int,
            "surrogateIP": bool,
            "surrogateIPEnforcedForKnownBrowsers": bool,
            "kerberosAuth": bool,
        }

        for field, field_type in validation_criteria.items():
            if field in gateway_options:
                if not isinstance(gateway_options[field], field_type):
                    return False, f"Invalid data type for '{field}' in gateway options."

        return True, "Gateway options are valid."
    """
    # Example GET request data
    data = {
        "xffForwardEnabled": False,
        "authRequired": False,
        "ofwEnabled": False,
        "ipsControl": False,
        "cautionEnabled": False,
        "aupEnabled": False,
        "sslScanEnabled": False,
        "zappSslScanEnabled": False,
        "aupBlockInternetUntilAccepted": False,
        "aupForceSslInspection": False,
        "aupTimeoutInDays": 0,
        "idleTimeInMinutes": 0,
        "surrogateRefreshTimeInMinutes": 0,
        "surrogateIP": False,
        "surrogateIPEnforcedForKnownBrowsers": False,
        "kerberosAuth": False,
    }

    # Validate the gateway options
    is_valid, message = validate_gateway_options(data)

    if is_valid:
        print("Gateway options are valid.")
    else:
        print("Gateway options validation failed:", message)
    """

    def get_vpn_location_endpoints(self, appliances=[], loop=10):
        self.step.genInfo("Fetching vpn location endpoints")
        app_ids = []
        for app in appliances:
            app_ids.append(self.getApplianceID(app))
        endpoints = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_VPNLOCATIONENDPOINTEXCEPTIONSETTING, app_ids)
        self.step.genInfo("vpn location endpoints fetched")
        return endpoints

    def get_discovered_ips(self, appliances=[], loop=10, expected=True):
        import ast
        self.step.genStep("Fetching discovered endpoint IPs")
        if expected:
            expected_count = 5
        elif not expected:
            expected_count = 0
        iter = 0
        loop_flag = True
        while iter < loop and loop_flag is True:
            discovered_ips = []
            endpoints = self.get_vpn_location_endpoints(appliances=appliances)
            self.step.genInfo(str(endpoints))

            for endpoint in endpoints:
                import json
                g = endpoint['generalInfo']
                g1 = json.loads(str(g))
                self.step.genInfo("endpoint['general_info'] is %s" % str(g1))
                general_info = ast.literal_eval(str(g1))
                if len(general_info) < expected_count:
                    loop_flag = True
                    self.step.genInfo("Looping..expected number of discovered IPs not found")
                    time.sleep(30)
                    break
                else:
                    loop_flag = False
                    if expected:
                        discovered_ips.append(general_info['fqdn1'])
                        discovered_ips.append(general_info['fqdn2'])

            iter += 1
        self.step.genInfo("discovered IPs: " + str(discovered_ips))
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
                loopback_orch_data = {
                    "loopbackPool": loopbackpool,
                    "interfaces": {
                        "20000": {
                            "mgmtIp": False,
                            "label": label_id,
                            "zone": zone_id
                        }
                    }
                }
                if self.gms_beyond960:
                    loopback_orch_data = {
                        "ipv4": loopback_orch_data
                    }
                data = {
                    vrf_id: loopback_orch_data
                }

        postGmsRestSession(GmsRestURL.LOOPBACK_ORCH, data)
        time.sleep(120) # waiting for config to get pushed
        self.step.genStep("Loopback orchestration configured/removed")

    def enable_zscaler_ipsla(self, enable=True):
        if enable:
            self.step.genInfo("Enabling Zscaler orchestration IPSLA")
        else:
            self.step.genInfo("Disabling Zscaler orchestration IPSLA")
        data = {'enableIpslaRuleOrchestration': enable}
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_IPSLASETTING, data)

    def configure_zscaler_ipsla(self, data=None, destination=None, mon_type="http-monitor", source_int="Loopback_Orch", interval=30, keepalive_interval=5, sampling_window=30, http_timeout=1, loss_up=0, loss_down=0, latency_up=0, latency_down=0, thresold_up=2, thresold_down=3, metric="metric-or" ):
        self.step.genStep("Configuring Zscaler orchestration IPSLA")
        if data is None:
            if mon_type == "http-monitor":
                if destination is None:
                    zscaler_cloud = ".". join(self.zscaler_cloud.split(".")[1:])
                    destination = "http://gateway." + zscaler_cloud + "/vpntest"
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
                    destination = "gateway." + ".". join(self.zscaler_cloud.split(".")[1:])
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
        self.enable_zscaler_ipsla()
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_IPSLARULE, data)
        time.sleep(120)
        self.step.genInfo("Configured Zscaler orchestration IPSLA")

    def check_ipsla_state(self, sp=None, dest_tunnel=None, expected_status="Up", loop=15, interval=30):
        self.step.genStep("Verifying IPSLA status for Zscaler tunnels in %s" % sp['name'])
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
        self.step.genInfo("IPSLA status for Zscaler tunnels verified in %s. All are in %s state" % (sp['name'], expected_status))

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

    def associate_appliance_to_zscaler(self,appliance_name_list=None,remove_all=False):
        nepk_list = []
        association_list = []
        if remove_all == False:
            if appliance_name_list is None:
                appliance_name_list = self.zs_appls
            for appl_name in appliance_name_list:
                nepk = self.gmsrest.getAppliancesNepk(appl_name)
                nepk_list.append(str(nepk))
                self.step.genInfo("nepk_list is %s" % nepk_list)
            
                association_list.append({"nePk":str(nepk),"priority":1})
            data = {"enabled":association_list}
            
        else:
            data={'enabled':[]}
        self.step.genInfo(data)
        ret = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_ASSOCIATION, data)
        self.step.genInfo(ret)
        time.sleep(120)
        self.step.genInfo("Appliance Succesfully associated with/removed from Zscaler")


    def getAuditLog(self, start_time=None, end_time=None, limit=100, log_level=1,duration=5):
        url = "action?startTime=%d&endTime=%d&limit=%d&logLevel=%d&&"
        if start_time == None and end_time == None:
            end_time = time.time()
            start_time = end_time - duration * 60
        result = getGmsRestSession(url % (start_time * 1000, end_time * 1000, limit, log_level))
        end_date_time = datetime.datetime.fromtimestamp(end_time).strftime("%Y-%m-%d %H:%M:%S")
        start_date_time = datetime.datetime.fromtimestamp(start_time).strftime("%Y-%m-%d %H:%M:%S")
        self.step.genInfo("Start Time:%s,End Time:%s" % (start_date_time,end_date_time))
        for log in result:
            self.step.genInfo(log)
        return result

    def verifyCreateOverlayAuditLog(self,AuditLog):
        Name1 = "Apply Overlay & Breakout Policies"
        Result1 = "New overlay added"
        Result2 = "ZscalerBIO"
        flag1,flag2 = False,False
        for log in AuditLog:

            if log['name'] == Name1 and log['completionStatus'] == True:
                flag1 =True
            if self.beyond9200:
                flag1 = True
            if Result1 in log['result'] and Result2 in log['result'] and log['completionStatus'] == True:
                flag2 = True

        if flag1 and flag2 == True:
            self.step.genInfo("Overlay Creation Found in AuditLog")
        else:
            assert_true(flag1 and flag2 == True ,"Overlay Creation Not found in AuditLog")

    def verifyDeleteOverlayAuditLog1(self,AuditLog):
        Result = 'Overlay deleted'
        Description='Overlay Configuration'
        Name = 'ZscalerBIO'
        flag = 0
        for log in AuditLog:
            if log['name'] == Name and Result in log['result']  and log ['description'] == Description:
                flag =1
        if flag == 1:
            self.step.genInfo("Overlay Deletion found in Audit Log")
        assert_true(flag == 1,"Overlay Deletion Not found in Audit Log")

    def verifyDeleteOverlayAuditLog2(self,AuditLog):
        Result = 'Overlay deleted, name: ZscalerBIO, id: 1'
        Description='Overlay Configuration'
        flag = 0
        for log in AuditLog:
            if Result in log['result']  and log ['description'] == Description:
                flag =1
        if flag == 1:
            self.step.genInfo("Overlay Deletion found in Audit Log")
        assert_true(flag == 1,"Overlay Deletion Not found in Audit Log")

    def verifyInterfaceLabelAdditionRemovalAuditLog(self,AuditLog):

        if self.beyond9200 or self.beyond9114:
            result = "Updated Zscaler interface configuration successfully"
            description = 'Zscaler interfaces'
        else:
            result = "Updated Zscaler configuration Successfully"
            description = 'Zscaler configuration'
        flag = 0
        for log in AuditLog:
            if description in log['description'] and log['completionStatus'] == True and result in log['result']:
                flag = 1
                self.step.genInfo("Interface Label addition found in AuditLog")
        assert_true(flag == 1,"Interface Label addition Not found in AuditLog")

    def verifyInterfaceLabelDeletionAuditLog(self,AuditLog):
        description1 = "Delete unmatched vpn entry from Zscaler"
        description2 = "Delete unmatched location entried from Zscaler"

        if self.beyond9200 or self.beyond9114:
            description1 = "Delete vpn entry from Zscaler"
            description2 = "Delete vpn location entry from Zscaler"

        flag1 = 0
        flag2 = 0
        for log in AuditLog:
            if  description1 in log['description']  and log['completionStatus'] == True :
                flag1 = 1
            if description2 in log['name']  and log['completionStatus'] == True:
                flag2 = 1
        if flag1 and flag2 == 1:
            self.step.genInfo("Interface Label deletion found in AuditLog")
        else:
            assert_true(flag1 == 1,"Interface Label deletion Not found in AuditLog")

    def verifyZscalerAssociationAuditLog(self,AuditLog):
        Name1 = "Add vpn entry to Zscaler"
        Name2 = "Add location entry to Zscaler"
        if self.beyond9200 or self.beyond9114:
            Name2 = "Add vpn location entry to Zscaler"
            Name3 = "Selected Zscaler IPSec endpoints "
            Name4 = "Select Zscaler IPSec endpoints"
        else:
            Name3 = "Find Zscaler endpoints"
            Name4 = Name3

        flag1,flag2,flag3 = 0,0,0
        for log in AuditLog:
            if  Name1 in log['description'] and Name1 == log['name'] and log['completionStatus'] == True:
                flag1 = 1
            if Name2 in log['description'] and Name2 == log['name'] and log['completionStatus'] == True:
                flag2 = 1
            if Name4 == log['description']  and Name3 in log['result'] and log['completionStatus'] == True:
                flag3 = 1
        if flag1 == 1 and flag2 == 1 and flag3 == 1:
            self.step.genInfo("Zscaler Association found in AuditLog")
        assert_true (flag1 == 1 and flag2 == 1 and flag3 == 1,"Zscaler Association Not found in AuditLog")

    def verifyZscalerAssociationRemoval(self,AuditLog):
        Result ='Updated appliance to Zscaler association'

        if self.beyond9200 or self.beyond9114:
            Name = "Zscaler appliance association"
        else:
            Name = 'Zscaler Internet Access -  Appliance to Zscaler association'

        flag = 0
        for log in AuditLog:
            if Result in log['result'] and log['name'] == Name and log['completionStatus'] == True:
                flag = 1
        if flag == 1:
            self.step.genInfo("Zscaler Association Removal found in AuditLog")
        assert_true (flag == 1 ,"Zscaler Association Removal Not found in AuditLog")

    def verifyApplyOverlayConfigurationAuditLog(self,AuditLog):
        Result = "added to overlay ZscalerBIO"
        Descr = "Overlay Configuration"
        flag = 0
        for log in AuditLog:
            if Result in log['result'] and log['description'] == Descr and log['completionStatus'] == True:
                flag = 1
        if flag == 1:
            self.step.genInfo("Zscaler BIO Applied Configuration found in AuditLog")
        assert_true (flag == 1 ,"Zscaler BIO Applied Configuration Not found in AuditLog")

    def verifyRemoveOverlayConfigurationAuditLog(self,AuditLog):
        Result = "was removed from overlay ZscalerBIO"
        flag = 0
        for log in AuditLog:
            if Result in log['result'] and log['completionStatus'] == True:
                flag = 1
        if flag == 1:
            self.step.genInfo("Zscaler BIO Removal Configuration found in AuditLog")
        assert_true (flag == 1 ,"Zscaler BIO Removal Configuration Not found in AuditLog")


    def verifyNoAuditLogs(self,AuditLog):
        if AuditLog == [] :
            self.step.genInfo('No Audit Logs Found')
        else:
            flag = 0
            result = "scaler"
            result1 = "Modify"
            result2 = "Create"
            result3 = "Delete"
            for log in AuditLog:
                if result in log or result1 in log or result2 in log or result3 in log:
                    flag = 1
                    self.step.genInfo("The Audit Log is %s" % log)

            if flag == 0:
                self.step.genInfo("NO Zscaler AuditLog Seen")

            assert_true(flag==0,'Some suspicious ZSCALER Audit Log Seen Please Check')


    def verifyLocationRemovalUpdateFromZscaler(self,AuditLog):

        if self.beyond9200 or self.beyond9114:
            Name = "Delete vpn entry from Zscaler"
        else:
            Name = "Update vpn and location info from Zscaler"
        flag = 0
        for log in AuditLog:
            if log['name'] == Name and log['completionStatus'] == True:
                flag = 1
        if flag == 1 :
            self.step.genInfo("Location Removed from Zscaler Update AuditLog Recieved")
        assert_true (flag == 1 , "Location Removed from Zscaler Update AuditLog NOT Recieved")

    def verifySublocationConfiguration(self,AuditLog):
        Name = "ed sublocation on Zscaler Internet Access"
        flag = 0
        for log in AuditLog:
            if Name in log['result'] :
                flag = 1
        if flag == 1 :
            self.step.genInfo("Sublocation Creation AuditLog Found")
        assert_true (flag == 1 , "Sublocation Creation AuditLog NOT Found")

    def verifyGatewayOptionsUpdationAuditLog(self,AuditLog):
        Name = "Update sublocation on Zscaler Internet Access"
        flag = 0
        for log in AuditLog:
            if Name == log['name']:
                flag = 1
        if flag == 1 :
            self.step.genInfo("Gateway Properties Updation AuditLog Found")

        assert_true(flag == 1 ,"Gateway Properties Updation AuditLog NOT Found")

    def verifyGatewayOptionsInternalIPUpdateAuditLog(self,AuditLog):
        if self.beyond9200 or self.beyond9114:
            Name1 = "Delete sublocation on Zscaler Internet Access"
        else:
            Name1 = "Bulk delete sublocation on Zscaler Internet Access"

        Name2 = "Create sublocation on Zscaler Internet Access"

        flag1,flag2=0,0
        for log in AuditLog:
            if Name1 == log['name']:
                flag1 = 1
            if Name2 == log['name']:
                flag2 = 1
        if flag1 == 1 or flag2 == 1 :
            self.step.genInfo('Internal IP Update - Sublocation Delete/Create AuditLog Found')
        assert_true(flag1 and flag2 ,"Internal IP Update - Sublocation Delete/Create AuditLog NOT Found")

    def verifySublocationRemovalAuditLog(self,AuditLog):
        Result = "Saved Zscaler location configuration successfully. Data: []"
        flag = 0
        for log in AuditLog:
            if Result in log["result"]:
                flag = 1
            if flag == 1:
                self.step.genInfo("Sublocation Removal found in Audit Log")
        assert_true(flag,"Sublocation Removal NOT found in Audit Log")

    def enableMultipleOrchForOneZscaler(self):
        self.step.genStep("Enable advanced property 'MultipleOrchestratorsForOneZscalerAccount'.")
        ap = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        ap['MultipleOrchestratorsForOneZscalerAccount'] = True
        putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, ap)

    def set_geo_location_for_appliances(self, sps=None):
        self.step.genInfo("Setting Geo Location For Appliances on GMS")
        if sps is None:
            sps = self.sps
        for app in sps:
            nepk = self.getApplianceID(app['name'])
            data = {"wx": -1,
                    "wy": -1,
                    "latitude": 37.56425094604492,
                    "longitude": -121.63404083251953
                    }
            postGmsRestSession("gms/grNode/forNePk?nePk=%s" % nepk, data)

    def configureIPSECGRETunnel(self,tunnel_type='ipsec'):
        self.step.genInfo("Changing Tunnel Settings for all labels to %s - Tunnels type" % tunnel_type)
        data = {
            "1": {
                "mode": tunnel_type,
                "ipSecSuiteB": "none",
                "autoMaxBandwidthEnabled": 'true',
                "authenticationAlgorithm": "sha1",
                "encryptionAlgorithm": "null",
                "ipsecAntiReplayWindow": "1024",
                "lifetime": 480,
                "lifebytes": 0,
                "pfs": 'false',
                "pfsgroup": "14",
                "ikeAuthenticationAlgorithm": "sha1",
                "ikeEncryptionAlgorithm": "aes128",
                "dhgroup": "2",
                "ikeLifetime": 1440,
                "dpdDelay": 10,
                "dpdRetry": 3,
                "idType": "address",
                "idStr": "",
                "exchangeMode": "aggressive",
                "ikeVersion": "2",
                "ikePrf": "auto"
            },
            "2": {
                "mode": tunnel_type,
                "ipSecSuiteB": "none",
                "autoMaxBandwidthEnabled": 'true',
                "authenticationAlgorithm": "sha1",
                "encryptionAlgorithm": "null",
                "ipsecAntiReplayWindow": "1024",
                "lifetime": 480,
                "lifebytes": 0,
                "pfs": 'false',
                "pfsgroup": "14",
                "ikeAuthenticationAlgorithm": "sha1",
                "ikeEncryptionAlgorithm": "aes128",
                "dhgroup": "2",
                "ikeLifetime": 1440,
                "dpdDelay": 10,
                "dpdRetry": 3,
                "idType": "address",
                "idStr": "",
                "exchangeMode": "aggressive",
                "ikeVersion": "2",
                "ikePrf": "auto"
            },
            "3": {
                "mode": tunnel_type,
                "ipSecSuiteB": "none",
                "autoMaxBandwidthEnabled": 'true',
                "authenticationAlgorithm": "sha1",
                "encryptionAlgorithm": "null",
                "ipsecAntiReplayWindow": "1024",
                "lifetime": 480,
                "lifebytes": 0,
                "pfs": 'false',
                "pfsgroup": "14",
                "ikeAuthenticationAlgorithm": "sha1",
                "ikeEncryptionAlgorithm": "aes128",
                "dhgroup": "2",
                "ikeLifetime": 1440,
                "dpdDelay": 10,
                "dpdRetry": 3,
                "idType": "address",
                "idStr": "",
                "exchangeMode": "aggressive",
                "ikeVersion": "2",
                "ikePrf": "auto"
            },
            "6": {
                "mode": tunnel_type,
                "ipSecSuiteB": "none",
                "autoMaxBandwidthEnabled": 'true',
                "authenticationAlgorithm": "sha1",
                "encryptionAlgorithm": "null",
                "ipsecAntiReplayWindow": "1024",
                "lifetime": 480,
                "lifebytes": 0,
                "pfs": 'false',
                "pfsgroup": "14",
                "ikeAuthenticationAlgorithm": "sha1",
                "ikeEncryptionAlgorithm": "aes128",
                "dhgroup": "2",
                "ikeLifetime": 1440,
                "dpdDelay": 10,
                "dpdRetry": 3,
                "idType": "address",
                "idStr": "",
                "exchangeMode": "aggressive",
                "ikeVersion": "2",
                "ikePrf": "auto"
            },
            "7": {
                "mode": tunnel_type,
                "ipSecSuiteB": "none",
                "autoMaxBandwidthEnabled": 'true',
                "authenticationAlgorithm": "sha1",
                "encryptionAlgorithm": "null",
                "ipsecAntiReplayWindow": "1024",
                "lifetime": 480,
                "lifebytes": 0,
                "pfs": 'false',
                "pfsgroup": "14",
                "ikeAuthenticationAlgorithm": "sha1",
                "ikeEncryptionAlgorithm": "aes128",
                "dhgroup": "2",
                "ikeLifetime": 1440,
                "dpdDelay": 10,
                "dpdRetry": 3,
                "idType": "address",
                "idStr": "",
                "exchangeMode": "aggressive",
                "ikeVersion": "2",
                "ikePrf": "auto"
            }
        }

        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING, data)

    def verifyZscalerConnectionStatus(self,nepk,label):
        label_id = self.get_label_id(label_names=[label], int_type='wan')
        key = str(nepk) + "_" + label_id[0]
        exp_dict = {key: 'Up'}
        resp = getGmsRestSession("thirdPartyServices/zscaler/connectionStatus?nePk=%s" % nepk)
        flag = 0
        if exp_dict == resp :
            self.step.genInfo("Connection status Up for nepk %s & label %s" % (nepk, label))
        else:
             assert("Connection status not up")

    def configure_zscaler_interface_tunnel_settings(self, label_list=None, mode="ipsec"):
        label_ids = self.get_label_id(label_names=label_list, int_type="wan")
        self.step.genStep("Configure tunnel mode to %s for labels %s" % (mode, label_list))
        data = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING)
        logging.info("Current tunnel settings: %s\n" % data)
        for k, v in data.items():
            if k in label_ids:
                data[k]["mode"] = mode
        logging.info("Data being posted: %s\n" % data)
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ZSCALER_INTERFACE_TUNNELSETTING, data)




