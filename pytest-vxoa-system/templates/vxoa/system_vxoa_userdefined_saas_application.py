import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import os

class SystemVxoaUserdefinedSaasApplicationTemp(FlowsHelpers,TestCase):
    """
    author: weiwei
    """
    #Overload the 'init' method to initialize or change variable
    def init(self):
        self.saasid ='25001'
        self.saasid_2='25002'
        self.saasid_3='25003'
        self.saasid_4='25004'
        self.saasid_5='25005'
        self.saasid_6='25006'
        self.saasid_7='25007'
        self.saasid_8='25008'
        self.saasid_9='25009'
        self.saasid_10='25010'

        self.appName='Ecorg'
        self.appName_2='Baidutest'
        self.appName_3='Athenahealthtest'
        self.appName_4='Airwatchtest'
        self.appName_5='Constantcontacttest'
        self.appName_6='Bluejeanstest'
        self.appName_7='Taobaotest'
        self.appName_8='Zhihutest'
        self.appName_9='Jdtest'
        self.appName_10='Sinatest'

        self.subnet_1=(lab_credentials.get('ip_2723') + "/16")
        self.subnet_2=(lab_credentials.get('ip_2675') + "/16")
        self.subnet_3=(lab_credentials.get('ip_3131') + "/16")
        self.subnet_4 =(lab_credentials.get('ip_2465') + "/16")
        self.reachableIp_1=(lab_credentials.get('ip_2724'))
        self.reachableIp_2=(lab_credentials.get('ip_2676'))
        self.reachableIp_3=(lab_credentials.get('ip_3132'))
        self.reachableIp_4 =(lab_credentials.get('ip_2466'))
        self.ca_rsa_data={"config":{"signing":{"":{"cert":"", "cert-substitution":True,"builtin_signing":False}}}}
        self.tunnel="sqasaas-vxa_<redacted-ip>_to_<redacted-ip>"
        '''
        athenahealth's subnet and reachableIp(below)
        '''
        self.subnet_5=(lab_credentials.get('ip_3116') + "/24")
        self.reachableIp_5=(lab_credentials.get('ip_3117'))
        self.subnet_6 = (lab_credentials.get('ip_3118') + "/24")
        self.reachableIp_6 = (lab_credentials.get('ip_3119'))
        self.subnet_7 = (lab_credentials.get('ip_3121') + "/24")
        self.reachableIp_7 = (lab_credentials.get('ip_3122'))
        self.subnet_8 = (lab_credentials.get('ip_3123') + "/24")
        self.reachableIp_8 = "<redacted-ip>"
        '''
        *.<redacted-domain>'s subnet and reachableIp(below)
        '''
        self.subnet_9 = (lab_credentials.get('ip_2435') + "/16")
        self.reachableIp_9 = "<redacted-ip>"
        '''
        air-watch.com's subnet and reachableIP(below)
        '''
        self.subnet_10=(lab_credentials.get('ip_2490') + "/16")
        self.reachableIp_10="<redacted-ip>"
        '''
        constantcontact.com's subnet and reachableIP(below)
        '''
        self.subnet_11 = (lab_credentials.get('ip_3114') + "/16")
        self.reachableIp_11 = "<redacted-ip>"
        '''
        bluejeans.com's subnet and reachableIP(below)
        '''
        self.subnet_12 = (lab_credentials.get('ip_3094') + "/16")
        self.reachableIp_12= "<redacted-ip>"
        '''
        taobao.com's subnet and reachableIP(below)
        '''
        self.subnet_13 = (lab_credentials.get('ip_2787') + "/16")
        self.reachableIp_13 = "<redacted-ip>"
        '''
        zhihu.com's subnet and reachableIP(below)
        '''
        self.subnet_14 = (lab_credentials.get('ip_2705') + "/16")
        self.reachableIp_14 = (lab_credentials.get('ip_2706'))
        self.subnet_14_2 = (lab_credentials.get('ip_2705') + "/16")
        self.reachableIp_14_2 = "<redacted-ip>"
        '''
        jd.com's subnet and reachableIP(below)
        '''
        self.subnet_15 = (lab_credentials.get('ip_2688') + "/16")
        self.reachableIp_15 = (lab_credentials.get('ip_2689'))
        self.subnet_16 = (lab_credentials.get('ip_2709') + "/16")
        self.reachableIp_16 = "<redacted-ip>"

        '''
        weibo.com's subnet and reachableIP(below)
        '''
        self.subnet_17 = (lab_credentials.get('ip_2720') + "/16")
        self.reachableIp_17 = (lab_credentials.get('ip_2721'))
        self.subnet_18 = (lab_credentials.get('ip_2720') + "/16")
        self.reachableIp_18 = "<redacted-ip>"
        '''
        www.adobe.com's subnet and reachableIP(below)
        '''
        self.subnet_19 = (lab_credentials.get('ip_3135') + "/16")
        self.reachableIp_19 = (lab_credentials.get('ip_3136'))



    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]['tgsess']
        self.wanem = createWanemCliSession()
        self.gmsrest = GmsRest()
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = [x['nePk'] for x in self.appliances]
        logger.info(self.nepks)
        logger.info(self.appliances)
        self.nepk = {}
        count = 0
        for i in self.appliances:
            self.nepk[i['hostName']] = self.nepks[count]
            count = count + 1
        logger.info(self.nepk)
        self.init()

    def addUserdefinedSaasApplication(self,domain="*.baidu.com"):
        self.step.genStep("Add the new application definition with type Compound.")
        data = {"appType": 7,
                "name": "Ecorg",
                "application": "Ecorg", "domains": [domain],
                "addresses":[{"subnet":self.subnet_1,"reachableIp":self.reachableIp_1,"pingMethod":"TCP","pingPort":443},
                             {"subnet":self.subnet_2,"reachableIp":self.reachableIp_2,"pingMethod":"TCP","pingPort":443},
                             {"subnet":self.subnet_3,"reachableIp":self.reachableIp_3,"pingMethod":"TCP","pingPort":443}],
                "mark": 1,
                "saasId":self.saasid}
        postGmsRestSession("applicationDefinition/saasClassification/%s"%(self.saasid), data)

    def addUserdefinedSaasApplicationMode2(self,domain="*.baidu.com"):
        self.step.genStep("Add the new application definition with type Compound.")
        data = {"appType": 7,
                "name": "Ecorg",
                "application": "Ecorg", "domains": [domain],
                "addresses":[{"subnet":self.subnet_4,"reachableIp":self.reachableIp_4,"pingMethod":"TCP","pingPort":443}],
                "mark": 1,
                "saasId":self.saasid}
        postGmsRestSession("applicationDefinition/saasClassification/%s"%(self.saasid), data)

    def addUserdefinedSaasApplicationMode3(self,name,application_name,domain):
        self.step.genStep("Add the new application definition with type Compound.")
        data = {"appType": 7,
                "name": name,
                "application":application_name, "domains": [domain],
                "addresses": [
                    {"subnet": self.subnet_5, "reachableIp": self.reachableIp_5, "pingMethod": "TCP", "pingPort": 443},
                    {"subnet": self.subnet_6, "reachableIp": self.reachableIp_6, "pingMethod": "TCP", "pingPort": 443},
                    {"subnet": self.subnet_7, "reachableIp": self.reachableIp_7, "pingMethod": "TCP", "pingPort": 443},
                    {"subnet": self.subnet_8, "reachableIp": self.reachableIp_8, "pingMethod": "TCP", "pingPort": 443}],
                "mark": 1,
                "saasId": self.saasid}
        postGmsRestSession("applicationDefinition/saasClassification/%s" % (self.saasid), data)


    def addUserdefinedSaasApplicationMode4(self,name="Ecorg",application_name="Ecorg",domain="*.<redacted-domain>"):
        self.step.genStep("Add the new application definition with type Compound.")
        data = {"appType": 7,
                "name":name,
                "application":application_name, "domains": [domain],
                "addresses":[{"subnet":self.subnet_9,"reachableIp":self.reachableIp_9,"pingMethod":"TCP","pingPort":443}],
                "mark": 1,
                "saasId":self.saasid}
        postGmsRestSession("applicationDefinition/saasClassification/%s"%(self.saasid), data)


    def addUserdefinedSaasApplicationCustom(self,name,application_name,domain,addresses,saasid):
        self.step.genStep("Add the new application definition with type Compound.")
        data = {"appType": 7,
                "name":name,
                "application":application_name, "domains": [domain],
                "addresses":addresses,
                "mark": 1,
                "saasId":saasid}
        postGmsRestSession("applicationDefinition/saasClassification/%s"%(saasid), data)


    def enableApplianceSaasOptimization(self):
        '''
        enable_saas = {"rtt_interval": 3600,
                       "enable": True,
                       "num_pings": 5,
                       "ping_src_intf": "none",
                       "user_modifed": False,
                       "application": []}
        appliancePost("cloudApplications/config", enable_saas)
        '''
        self.spsessions[0].execute("saas enable")
        self.spsessions[1].execute("saas enable")


    def enableApplianceSaasOptimizationCustom(self,enable_flag,src_intf,otherapp='no'):

        enable_saas = {"rtt_interval": 3600,
                       "enable": enable_flag,
                       "num_pings": 5,
                       "ping_src_intf":src_intf,
                       "user_modifed": False,
                       "application": []}
        appliancePost("cloudApplications/config", enable_saas,otherapp)



    def synchronizeApplianceConfiguration(self):
        self.step.genStep("synchronize spa and spb on gms.")
        # resync_data = {"ids": ["0.NE", "1.NE"]}
        resync_data = {"ids": [self.nepk['SqaSaaS-VXA'], self.nepk['SqaSaaS-VXB']]}		
        postGmsRestSession("applianceResync", resync_data)

    def decryptUseCaCertificate(self):
        self.step.genStep("on appliance,enable Decrypt-Use CA certificate.")
        data={"config":{"signing":{},"cert-substitution":True,"builtin_signing":True}}
        appliancePost("sslSubstituteCert",data)
        appliancePost("sslSubstituteCert", data,'yes')

    def doNotDecryptSslTraffic(self):
        self.step.genStep("on appliance,do not decrypt ssl traffic")
        data={"config":{"signing":{},"cert-substitution":False,"builtin_signing":True}}
        appliancePost("sslSubstituteCert",data)
        appliancePost("sslSubstituteCert", data,'yes')

    def decryptUserCaCertificateCustomCa(self):
        '''
        on spa and spb,enable decrypt-use ca certificate and custom ca certificate
        '''
        appliancePost("sslSubstituteCert",self.ca_rsa_data)
        appliancePost("sslSubstituteCert", self.ca_rsa_data,'yes')


    def deleteGmsUserdefinedSaasApplication(self,saasid='25001'):
        deleteGmsRestSession("applicationDefinition/saasClassification/%s"%(saasid))


    def changeSaasAppOptimizeOnAppliance(self,flag,otherapp='no',appName="Ecorg"):
        self.step.genStep("On appliance,enable or disable a userdefined saas app's optimize")

        allCloudRes = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG)
        if allCloudRes != {} and 'application' in allCloudRes:
            for appNum in allCloudRes['application']:
                if allCloudRes['application'][appNum]['app_name'] == appName:
                    json_data = {"num_pings": allCloudRes['num_pings'],
                                 "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                                  "self": allCloudRes['application'][appNum]['self'],
                                                  "ssl_enabled": allCloudRes['application'][appNum]['ssl_enabled'],
                                                  "enabled": False,
                                                  "app_name": appName,
                                                  "ports": "",
                                                  "client_enabled": flag,
                                                  "rtt_threshold": allCloudRes['application'][appNum]['rtt_threshold'],
                                                  "user_modified": allCloudRes['application'][appNum]['user_modified']}],
                                 "rtt_interval": allCloudRes['rtt_interval'],
                                 "enable": True,
                                 "user_modifed": allCloudRes['user_modifed']
                                 }
                    res = appliancePost(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data,otherapp)
                    self.step.genInfo('Successfully applied SaaS Optimization changes, SaaSAppName:%s' % self.appName)


    def changeSaasOptimizeAdvertiseOnAppliance(self,flag,advertise_value,rtt_threshold,otherapp='no',appName="Ecorg"):
        self.step.genStep("On appliance,change optimize,advertise and rtt_threshold")

        allCloudRes = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG)
        if allCloudRes != {} and 'application' in allCloudRes:
            for appNum in allCloudRes['application']:
                if allCloudRes['application'][appNum]['app_name'] ==appName:
                    json_data = {"num_pings": allCloudRes['num_pings'],
                                 "application": [{"domain": allCloudRes['application'][appNum]['domain'],
                                                  "self": allCloudRes['application'][appNum]['self'],
                                                  "ssl_enabled": allCloudRes['application'][appNum]['ssl_enabled'],
                                                  "enabled": advertise_value,
                                                  "app_name":appName,
                                                  "ports": "",
                                                  "client_enabled": flag,
                                                  "rtt_threshold": rtt_threshold,
                                                  "user_modified": allCloudRes['application'][appNum]['user_modified']}],
                                 "rtt_interval": allCloudRes['rtt_interval'],
                                 "enable": True,
                                 "user_modifed": allCloudRes['user_modifed']
                                 }
                    res = appliancePost(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data,otherapp)
                    self.step.genInfo('Successfully applied SaaS optimize,advertise,rtt_threshold changes, SaaSAppName:%s' % self.appName)


    def configureRttIntervalAndInterface(self,ping_src_intf,rtt_interval,otherapp='no'):
        self.step.genStep("On appliance,change optimize,advertise and rtt_threshold")
        allCloudRes = applianceGet(RestURL.CLOUD_APPLICATIONS_CONFIG)
        if allCloudRes != {} and 'application' in allCloudRes:
            for appNum in allCloudRes['application']:
                if allCloudRes['application'][appNum]['app_name'] == self.appName:
                    json_data = {"num_pings": allCloudRes['num_pings'],
                                 "ping_src_intf":ping_src_intf,
                                 "rtt_interval":rtt_interval,
                                 "enable": True,
                                 "user_modifed": allCloudRes['user_modifed']
                                 }
                    res = appliancePost(RestURL.CLOUD_APPLICATIONS_CONFIG, json_data,otherapp)


    def verifySaasUserdefinedAppInFlows(self,flows_data):
        '''
        check Ecorg and sqasaas in flows
        '''
        counter = 0
        target_data = []
        for col_data in flows_data["flows"]:
            marker_1 = 0
            marker_2 = 0
            for list_col_data in col_data:
                if 'Ecorg' in str(list_col_data):
                    marker_1 = 1
                if 'saasspa' in str(list_col_data):
                    marker_2 = 1
                if marker_1 == 1 and marker_2 == 1:
                    target_data = flows_data["flows"][counter]
                    break
            counter = counter + 1
        assert_true(target_data)
        self.step.genStep("then openssl flows %s" % (target_data))
        return target_data


    def verifySaasTrafficTakesOptimalPath(self,flows_data):
        '''
        Verify that saas traffic takes the optimal path(either breakout locally or through tunnel to other peer)
        based on the lower RTT value.
        '''
        counter = 0
        target_data = []
        for col_data in flows_data["flows"]:
            marker_1 = 0
            marker_2 = 0
            for list_col_data in col_data:
                if 'Ecorg' in str(list_col_data):
                    marker_1 = 1
                if self.reachableIp_1 in str(list_col_data) or self.reachableIp_2 in str(list_col_data) or self.reachableIp_3 in str(list_col_data) :
                    marker_2 = 1
                if marker_1 == 1 and marker_2 == 1:
                    target_data = flows_data["flows"][counter]
                    break
            counter = counter + 1
        assert_true(target_data)
        self.step.genStep("then openssl flows %s" % (target_data))
        return target_data

    def verifySaasTrafficTakesOptimalPathMode2(self,flows_data):
        '''
        Verify that saas traffic takes the optimal path(either breakout locally or through tunnel to other peer)
        based on the lower RTT value.
        '''
        counter = 0
        target_data = []
        for col_data in flows_data["flows"]:
            marker_1 = 0
            marker_2 = 0
            for list_col_data in col_data:
                if 'Ecorg' in str(list_col_data):
                    marker_1 = 1
                if self.reachableIp_4 in str(list_col_data):
                    marker_2 = 1
                if marker_1 == 1 and marker_2 == 1:
                    target_data = flows_data["flows"][counter]
                    break
            counter = counter + 1
        assert_true(target_data)
        self.step.genStep("then openssl flows %s" % (target_data))
        return target_data

    def verifySaasUserdefinedAppInFlowsParameters(self,flows_data,arg1,arg2):
        '''
        check Ecorg and sqasaas in flows(parameters)
        '''
        counter = 0
        target_data = []
        for col_data in flows_data["flows"]:
            marker_1 = 0
            marker_2 = 0
            for list_col_data in col_data:
                if arg1 in str(list_col_data):
                    marker_1 = 1
                if arg2 in str(list_col_data):
                    marker_2 = 1
                if marker_1 == 1 and marker_2 == 1:
                    target_data = flows_data["flows"][counter]
                    break
            counter = counter + 1
        assert_true(target_data)
        self.step.genStep("then openssl flows %s" % (target_data))
        return target_data



    def configureHubSite(self,value_networkRole,value_networkRole2):
        # self.step.genStep("change state of appliance's Hub Site,Not a hub--2,Hub--1,appliance-vxa--1.NE,appliance-vxb--0.NE")
        # data={"id":"1.NE","networkRole":value_networkRole,"site":"","sitePriority":0,"userName":"admin","password":"","groupId":"3.Network","IP":"<redacted-ip>","webProtocolType":3,"hasUnsavedChanges":False,"rebootRequired":False,"model":"VX-1000","hardwareRevision":"207003004000 Rev 58193","hostName":"sqasaas-vxa","mode":"server","bypass":False,"startupTime":"","webProtocol":"BOTH","systemBandwidth":4000,"state":1,"dynamicUuid":"","discoveredFrom":1,"latitude":"","longitude":"","reachabilityChannel":1,"ip":"<redacted-ip>","nePk":"1.NE"}
        # data2={"id":"0.NE","networkRole":value_networkRole2,"site":"","sitePriority":0,"userName":"admin","password":"","groupId":"3.Network","IP":"<redacted-ip>","webProtocolType":3,"hasUnsavedChanges":False,"rebootRequired":False,"model":"VX-1000","hardwareRevision":"208001005010 Rev 70076","hostName":"sqasaas-vxb","mode":"server","bypass":False,"startupTime":"","webProtocol":"BOTH","systemBandwidth":4000,"state":1,"dynamicUuid":"","discoveredFrom":1,"latitude":"","longitude":"","reachabilityChannel":1,"ip":"<redacted-ip>","nePk":"0.NE"}

        # postGmsRestSession("appliance/1.NE",data)
        # postGmsRestSession("appliance/0.NE",data2)

        self.step.genStep("change state of appliance's Hub Site,Not a hub--2,Hub--1,appliance-vxa--%s,appliance-vxb--%s" % (self.nepk['SqaSaaS-VXA'], self.nepk['SqaSaaS-VXA']))
        data={"id":self.nepk['SqaSaaS-VXA'],"networkRole":value_networkRole,"site":"","sitePriority":0,"userName":"admin","password":"","groupId":"3.Network","IP":(lab_credentials.get('ip_2164')),"webProtocolType":3,"hasUnsavedChanges":False,"rebootRequired":False,"model":"VX-1000","hardwareRevision":"207003004000 Rev 58193","hostName":"SqaSaaS-VXA","mode":"server","bypass":False,"startupTime":"","webProtocol":"BOTH","systemBandwidth":4000,"state":1,"dynamicUuid":"","discoveredFrom":1,"latitude":"","longitude":"","reachabilityChannel":1,"ip":(lab_credentials.get('ip_2164')),"nePk":"self.nepk['SqaSaaS-VXA']"}
        data2={"id":self.nepk['SqaSaaS-VXB'],"networkRole":value_networkRole2,"site":"","sitePriority":0,"userName":"admin","password":"","groupId":"3.Network","IP":(lab_credentials.get('ip_2564')),"webProtocolType":3,"hasUnsavedChanges":False,"rebootRequired":False,"model":"VX-1000","hardwareRevision":"208001005010 Rev 70076","hostName":"SqaSaaS-VXB","mode":"server","bypass":False,"startupTime":"","webProtocol":"BOTH","systemBandwidth":4000,"state":1,"dynamicUuid":"","discoveredFrom":1,"latitude":"","longitude":"","reachabilityChannel":1,"ip":(lab_credentials.get('ip_2564')),"nePk":"self.nepk['SqaSaaS-VXB']"}

        postGmsRestSession(("appliance/%s" % (self.nepk['SqaSaaS-VXA'])), data)
        postGmsRestSession(("appliance/%s" % (self.nepk['SqaSaaS-VXB'])), data2)


    def verifyTcpAndSslAccelerationStatusInFlowdetails(self,target_data,flag_tcp,flag_ssl):
        """
        verify TCP Acceleration Status and SSL Acceleration Status in flow details
        """
        raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (target_data[0], target_data[1]))
        if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369') + '_84107')):
            details_optimization = raw_info[1]
            details_optimization=details_optimization['Optimization']['Optimization']
        else:
            details_optimization = raw_info[0]
            details_optimization=details_optimization['General']['Optimization']

        for test in details_optimization:
            if "TCP Acceleration Status" in list(test.keys()):
                self.step.genStep("TCP Acceleration Status: %s"%(test["TCP Acceleration Status"]))
                assert_true(test["TCP Acceleration Status"],flag_tcp)
            if "SSL Acceleration Status" in list(test.keys()):
                self.step.genStep("SSL Acceleration Status: %s"%(test["SSL Acceleration Status"]))
                assert_true(test["SSL Acceleration Status"],flag_ssl)

    def verifyTxActionInFlowdetails(self,target_data,flag_txaction):
        """
        verify tx action in flow details
        """
        raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (target_data[0], target_data[1]))
        details_optimization = raw_info[0]['General']['Route']
        for test in details_optimization:
            if "Tx Action" in list(test.keys()):
                self.step.genStep("Tx Action: %s"%(test["Tx Action"]))
                assert_true(test["Tx Action"],flag_txaction)


    def verifyUserdefinedSaasAppSubnetsOnApplianceRoutes(self):
        """
        verify userdefined saas app's subnets on appliance-a on routes
        """
        count=0
        routes_data = applianceGet("subnets3/all")
        routes_data_str = routes_data["subnets"]["entries"]
        for test_data in routes_data_str:
            if test_data["state"]["prefix"]==self.subnet_1 and test_data["state"]["saasAppName"]=="Ecorg":
                self.step.genStep("Userdefined saas application's subnets is %s"%(test_data["state"]["prefix"]))
                count=count+1
            if test_data["state"]["prefix"]==self.subnet_2 and test_data["state"]["saasAppName"]=="Ecorg":
                self.step.genStep("Userdefined saas application's subnets is %s"%(test_data["state"]["prefix"]))
                count = count + 1
            if test_data["state"]["prefix"]==self.subnet_3 and test_data["state"]["saasAppName"]=="Ecorg":
                self.step.genStep("Userdefined saas application's subnets is %s"%(test_data["state"]["prefix"]))
                count = count + 1
        if count>=3:
            self.step.genStep("Userdefined saas application's subnets is on spa's routes")
        else:
            self.step.genStep("Userdefined saas application's subnets is not on spa's routes")


    def getSpbMinValueOfRtt(self):
        """
        on spb's monitoring,get application of min rtt vlaue
        :return:
        """
        monitoring_data = applianceGet("cloudApplications/monitor", other_app='yes')
        monitoring_str = monitoring_data['subnets']
        a = monitoring_str[0]['rtt']
        i = 0
        for test in monitoring_str:
            if a > test['rtt']:
                a = test['rtt']
                i = i + 1
        return monitoring_str[i]


    def getSpaMinValueOfRtt(self,compare_value1):
        """
        on spa's routes,get application of min rtt value
        :param compare_value1:
        :return:
        """
        compare_value2 = {}
        routes_data2 = applianceGet("subnets3/all")
        routes_data_str2 = routes_data2["subnets"]["entries"]
        for test in routes_data_str2:
            if test['state']['prefix'] == compare_value1['subnet']:
                compare_value2 = test
        return compare_value2


    def before(self):
        pass

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            self.step.genStep("delete userdefined saas application on gms")
            self.deleteGmsUserdefinedSaasApplication()
            self.synchronizeApplianceConfiguration()
            time.sleep(300)
            spa_saas_data2 = applianceGet("cloudApplications/config")
            assert_false('25001' in list(spa_saas_data2['application'].keys()))
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

